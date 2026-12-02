// Module spine (cq-w0-construct): the per-instruction dispatch of construct() (cq-arch table).
//
// Classical instructions are copied with their operands remapped. Every other instruction goes to
// the module the cq-arch dispatch table names; this file decides only which. Terminators and phis of
// the walked function belong to the walker (Construct.cpp).
#include "SpineInternal.h"

#include "cq/Abi.h"
#include "cq/Aggregates.h"
#include "cq/Effects.h"
#include "cq/Bus.h"
#include "cq/Rotation.h"
#include "cq/Switch.h"
#include "llvm/ADT/SetVector.h"
#include "llvm/Analysis/CFG.h"
#include "llvm/Analysis/PostDominators.h"
#include "llvm/Analysis/ValueTracking.h"
#include "llvm/IR/CFG.h"
#include "llvm/IR/Constants.h"
#include "cq/Loops.h"
#include "llvm/ADT/SmallPtrSet.h"
#include "llvm/IR/InstIterator.h"
#include "llvm/IR/IntrinsicInst.h"
#include "llvm/IR/Operator.h"
#include "llvm/Support/raw_ostream.h"

using namespace llvm;

namespace cq::spine {

namespace {

// A quantum i1 whose only users are branch conditions that pred expanded into their terms (rule 8:
// the condition has a classical factor, so no edge predicate uses it as one atom) has no rail to
// compute: its terms are the flags and the classical factor is a classical branch.
bool onlyFactoredConditions(LoweringContext &ctx, const Instruction &I) {
  if (!I.getType()->isIntegerTy(1) || I.use_empty() || spine::shared(ctx).conditionAsData)
    return false;
  Pred whole = Pred::atom(&I);
  for (const User *u : I.users()) {
    auto *br = dyn_cast<BranchInst>(u);
    if (!br || !br->isConditional() || br->getCondition() != &I || br->getFunction() != I.getFunction())
      return false;
    // Rule 14: a trip of a loop reads its test whole, as one atom of the trip's predicates (cq-s7c4). A test made
    // before the loop (-O1 hoists `c && q`, q and c invariant) has no later place to be computed in.
    {
      SmallPtrSet<const BasicBlock *, 16> seen;
      SmallVector<const BasicBlock *, 16> work(succ_begin(br->getParent()), succ_end(br->getParent()));
      bool cycle = false, backToDef = false;
      while (!work.empty()) {
        const BasicBlock *x = work.pop_back_val();
        cycle |= x == br->getParent();
        backToDef |= x == I.getParent();
        if (seen.insert(x).second)
          work.append(succ_begin(x), succ_end(x));
      }
      if (cycle && !backToDef)
        return false;
    }
    for (const BasicBlock *s : br->successors()) {
      const Pred &e = ctx.preds().edge(br->getParent(), s);
      if (e.isBottom())
        continue;
      if ((e & !whole).isBottom() || (e & whole).isBottom())
        return false;
    }
  }
  return true;
}

// Rule 8: -O1's logical select of two flags, read by branches alone: a conjunction of flags is and_i1 into a fresh |0>, a
// disjunction or_i1 (138).
bool lowerFlagSelect(LoweringContext &ctx, SelectInst &sel) {
  if (!sel.getType()->isIntegerTy(1) || sel.use_empty() || spine::shared(ctx).conditionAsData ||
      !all_of(sel.users(), [](const User *u) { return isa<BranchInst>(u); }))
    return false;
  auto *t = dyn_cast<ConstantInt>(sel.getTrueValue());
  auto *f = dyn_cast<ConstantInt>(sel.getFalseValue());
  bool isAnd = f && f->isZero() && !t, isOr = t && t->isOne() && !f;
  if (!isAnd && !isOr)
    return false;
  Operand a = ctx.operand(sel.getCondition()), b = ctx.operand(isAnd ? sel.getTrueValue() : sel.getFalseValue());
  if (!a.handle || !b.handle)
    return false;
  RailType i1{Kind::Int, 1};
  CallInst *r = ctx.emitCore(abi::CoreSpec{abi::Core::Alloc, i1}, {ConstantInt::getFalse(ctx.M.getContext())});
  RailId rid = ctx.unc().recordSeed(r);
  abi::CoreSpec g{isAnd ? abi::Core::AndI1 : abi::Core::OrI1, i1};
  CallInst *c = ctx.emitCore(g, {a.v, b.v, r});
  ctx.unc().recordCore(c, g, {a, b, Operand{r, true}}, rid);
  spine::bindOperand(ctx, &sel, Operand{r, true});
  return true;
}

// Rule 8: a mixed i1 used as data, -O1's logical select over a classical condition and a constant
// arm: c ? q : false = q & c, c ? true : q = q | c (and their negated-c forms) is the i1 template
// with c as the literal (rule 4, the handle first).
bool lowerLogicalSelect(LoweringContext &ctx, SelectInst &sel) {
  if (!sel.getType()->isIntegerTy(1))
    return false;
  auto *t = dyn_cast<ConstantInt>(sel.getTrueValue());
  auto *f = dyn_cast<ConstantInt>(sel.getFalseValue());
  const Value *q;
  const char *op;
  bool negC;
  if (f && f->isZero() && !t) { q = sel.getTrueValue(); op = "and"; negC = false; }        // c & q
  else if (t && t->isOne() && !f) { q = sel.getFalseValue(); op = "or"; negC = false; }     // c | q
  else if (t && t->isZero() && !f) { q = sel.getFalseValue(); op = "and"; negC = true; }    // !c & q
  else if (f && f->isOne() && !t) { q = sel.getTrueValue(); op = "or"; negC = true; }       // !c | q
  else
    return false;
  Operand h = ctx.operand(q), c = ctx.operand(sel.getCondition());
  if (!h.handle || c.handle)
    return false;
  Value *lit = negC ? ctx.B().CreateNot(c.v) : c.v;
  abi::TemplateSpec spec;
  spec.op = op;
  spec.w = RailType{Kind::Int, 1};
  spec.shape = "hl";
  ctx.emitTemplate(spec, {h, Operand{lit, false}}, &sel);
  return true;
}

// Rule 20: a load or store. A load of a host-resident object, and a store into one with no quantum predicate in
// scope, keep the plain instruction; every other access is the bus (rule 5). Volatile is rule 24's.
void lowerMemoryAccess(LoweringContext &ctx, Instruction &I) {
  if (auto *ld = dyn_cast<LoadInst>(&I)) {
    if (ld->isVolatile())
      return conc::lowerVolatile(ctx, I);
    if (bus::hostAccess(ctx, I)) {
      if (isQ(ctx, ld))
        internalError("spine: a load of a host-resident object that taint calls quantum", ld);
      bindOperand(ctx, ld, Operand{copyClassical(ctx, I), false});
      return;
    }
    return bus::lowerLoad(ctx, *ld);
  }
  auto *st = cast<StoreInst>(&I);
  if (st->isVolatile())
    return conc::lowerVolatile(ctx, I);
  if (bus::hostAccess(ctx, I) && !isQ(ctx, st->getValueOperand())) {
    copyClassical(ctx, I);
    return;
  }
  bus::lowerStore(ctx, *st);
}

// Rule 12 under a rule-14 trip (cq-99f7): the trip predicate is quantum, so a classical-angle phase is
// never global: rz_i1 on the trip's control (the trip rail, or its conjunction with the block's
// quantum part).
void lowerTripPhase(LoweringContext &ctx, CallInst &cqPhi) {
  if (cqPhi.arg_size() != 1)
    internalError("spine: cq_phi with other than one argument", &cqPhi);
  if (ctx.S.pure)
    return;   // a _pure clone is the clone without its phase effects (CR §1.4)
  Operand angle = ctx.operand(cqPhi.getArgOperand(0));
  if (angle.handle)
    internalError("spine: a classical cq_phi angle whose operand is a rail", &cqPhi);
  Value *f = ctx.currentFlag();
  if (!f)
    internalError("spine: no control under a trip flag", &cqPhi);
  ctx.emitCore(abi::CoreSpec{abi::Core::RzI1, RailType{Kind::Int, 1}}, {f, angle.v});
}

// cq-5n3n (CR rule 17 with rule 5): a region inverts only its own gates. A rail the region computed is
// uncomputed inside it, before the end marker (its compute/uncompute pair reverses into itself), and an
// original value read after the end (a later instruction, or a quantum branch whose arms run on past the
// end: its condition is an atom of later predicates) is recomputed right after the end from its operands
// (pure instructions only: arithmetic, comparisons, casts, selects, freeze). A value that cannot be
// recomputed keeps its rail past the end, as before.
// cq-xdp8z (CR rule 17: "A bus load is repeated like any pure instruction when no memory version change lies between
// the begin and the repeat"): with `loads`, a non-volatile load and its address arithmetic (a GEP) are recomputed too.
// A load of a constant global reads what no store produced (a store to it is UB), so it is repeated whatever lies between.
bool recomputable(const Instruction *I, bool loads) {
  if (auto *L = dyn_cast<LoadInst>(I)) {
    auto *G = dyn_cast<GlobalVariable>(getUnderlyingObject(L->getPointerOperand()));
    return !L->isVolatile() && (loads || (G && G->isConstant()));
  }
  return isa<BinaryOperator>(I) || isa<CmpInst>(I) || isa<CastInst>(I) || isa<SelectInst>(I) || isa<FreezeInst>(I) ||
         isa<UnaryOperator>(I) || isa<GetElementPtrInst>(I);
}

// Rule 17 with rule 5: does a memory version change (or an effect entry) lie between the region's begin and `from` (the
// end marker, or a flush point, itself included)? Walks back from `from` to the begin on every path; a nested region
// passed on the way is crossed whole.
bool versionChangeSinceBegin(LoweringContext &ctx, const Instruction &from) {
  SmallPtrSet<const BasicBlock *, 16> seen;
  SmallVector<std::pair<const Instruction *, unsigned>, 8> work{{&from, 0}};
  while (!work.empty()) {
    auto [start, depth] = work.pop_back_val();
    bool atBegin = false;
    for (const Instruction *I = start; I && !atBegin; I = I->getPrevNode()) {
      if (auto *CB = dyn_cast<CallBase>(I)) {
        calls::Class c = calls::classify(*CB, ctx.T, ctx.S);
        if (c == calls::Class::InvertEnd && I != &from)
          ++depth;
        else if (c == calls::Class::InvertBegin)
          atBegin = depth-- == 0;
        else if (ctx.T.isEffectEntry(*CB, ctx.S))
          return true;
      }
      if (bus::versionChange(ctx, *I))
        return true;
    }
    if (!atBegin)
      for (const BasicBlock *P : predecessors(start->getParent()))
        if (seen.insert(P).second)
          work.push_back({P->getTerminator(), depth});
  }
  return false;
}

// CR rule 17: `origEnd` is the region's end marker (at == nullptr: the cqrt_invert_end right before the builder) or a
// flush point lowered inside the region (`at` the first instruction its lowering emitted, `limit` the rail count before
// it: the rails its own lowering made are no candidates). A flush point closes a segment as the end closes the region:
// a rail made in the segment and read after the point is uncomputed before it and made again after it (its compute and
// its uncompute never straddle a flush point).
void closeRegionRails(LoweringContext &ctx, const Instruction &origEnd, Instruction *at = nullptr,
                      RailId limit = ~0u) {
  IRBuilder<> &B = ctx.B();
  if (!at && B.GetInsertPoint() == B.GetInsertBlock()->begin())
    internalError("spine: no cqrt_invert_end before the builder", &origEnd);
  Instruction *endCall = at ? at : &*std::prev(B.GetInsertPoint());
  Shared &sh = shared(ctx);
  // handle -> the original values bound to it
  DenseMap<const Value *, SmallVector<const Value *, 2>> origOf;
  for (auto &[orig, ops] : sh.binds)
    for (const Operand &o : ops)
      if (o.handle)
        origOf[o.v].push_back(orig);
  const Function &F = *origEnd.getFunction();
  PostDominatorTree PDT(const_cast<Function &>(F));
  const bool loads = !versionChangeSinceBegin(ctx, origEnd);
  auto liveAfter = [&](const Value *V) {
    for (const User *u : V->users()) {
      auto *U = dyn_cast<Instruction>(u);
      if (!U || U->getFunction() != &F)
        continue;
      if (U->isTerminator()) {
        // A branch whose arms run on past the end (the end lies in one of them): its condition is an atom
        // of the predicates after the end. One whose arms join before the end is read no more.
        if (isPotentiallyReachable(&origEnd, U))
          return true;   // a branch after the end
        if (isPotentiallyReachable(U, &origEnd) && !PDT.dominates(origEnd.getParent(), U->getParent()))
          return true;
        continue;
      }
      if (auto *P = dyn_cast<PHINode>(U)) {
        for (unsigned i = 0; i < P->getNumIncomingValues(); ++i)
          if (P->getIncomingValue(i) == V && isPotentiallyReachable(&origEnd, P->getIncomingBlock(i)->getTerminator()))
            return true;
        continue;
      }
      if (U != &origEnd && isPotentiallyReachable(&origEnd, U))
        return true;
    }
    return false;
  };
  // Kept past the end: a value read after it that is no pure instruction, and every such value a pure one
  // read after it is computed from (the recomputation reads it).
  SmallPtrSet<const Value *, 16> keepSet, seen;
  // cq-82krl (rule 3 view phi, Views.cpp): a view phi's wide value is a zext of its register rail R, recomputed after
  // the end from R (which stays); kept past the end, its _unc would follow the region's reversed gates on R.
  SmallPtrSet<const Value *, 4> keepRails;
  auto wideView = [&](const Instruction *I) -> Value * {
    auto it = sh.views.find(I);
    // cq-ng1no: also a register's next value that is a zext view of its rail (a bool xor in a rolled loop).
    return (isa<PHINode>(I) || isa<ZExtInst>(I)) && it != sh.views.end() && !it->second.cell ? it->second.rail : nullptr;
  };
  std::function<void(const Value *)> operandsOf = [&](const Value *V) {
    auto *I = dyn_cast<Instruction>(V);
    if (!I || I->getFunction() != &F || !seen.insert(I).second)
      return;
    if (Value *R = wideView(I)) {
      keepRails.insert(R);
      return;
    }
    if (bus::reloadChainValue(ctx, *I, false))
      return;   // cq-xdp8z: a chain value its cell holds is loaded again after the end, its rail made in the region is not kept
    if (!recomputable(I, loads)) {
      keepSet.insert(I);
      return;
    }
    for (const Use &u : I->operands())
      operandsOf(u.get());
  };
  for (auto &[orig, ops] : sh.binds)
    if (liveAfter(orig))
      operandsOf(orig);
  auto keep = [&](Value *h) {
    if (limit != ~0u && ctx.unc().recorded(h) && ctx.unc().idOf(h) >= limit)
      return true;   // made by the flush point's own lowering
    if (keepRails.count(h))
      return true;
    auto it = origOf.find(h);
    if (it == origOf.end())
      return false;   // a rail of the lowering's own (a flag, a scratch): pred makes flags afresh where read
    return any_of(it->second, [&](const Value *V) { return keepSet.count(V) != 0; });
  };
  // cq-hbydr (CR rule 6 with rule 17): resolving the rails the region made drops every clean-up a garbage rail reads
  // (pruneCleanups), at this point: that of an old value made before the region whose image the region made and
  // uncomputes (recomputed below), and that of each older link of a chain whose newest image is still pending, garbage
  // until a later update cleans it, and, through those, the links below. Rule 6 asks deadness at the clean-up point,
  // which no longer depends on the region: each such old value is requested again, the newest from the recomputed update
  // (ruleSixAfter below), the others as at their updates once that is done (ruleSixRetry). Each keeps its mark until its
  // turn, so the recomputed update sees the old value as an image, not as garbage.
  auto liveRail = [&](Value *h) { return ctx.unc().recorded(h) && ctx.unc().liveRole(ctx.unc().idOf(h)).has_value(); };
  auto railOf = [&](const Shared::PendingSix &e) -> Value * {
    auto bi = sh.binds.find(e.Y);
    return bi != sh.binds.end() && bi->second.size() == 1 && bi->second.front().handle ? bi->second.front().v : nullptr;
  };
  auto cleaned = [&](Value *h) { return h && liveRail(h) && ctx.unc().hasCleanup(ctx.unc().idOf(h)); };
  SmallVector<size_t, 8> had;
  for (size_t i = 0; i < sh.ruleSixOrigin.size(); ++i)
    if (sh.ruleSixOrigin[i].ctx == &ctx && cleaned(railOf(sh.ruleSixOrigin[i])))
      had.push_back(i);
  SmallVector<Value *, 8> resolved =
      at ? ctx.unc().resolveSegment(endCall, keep, !ctx.loopUnit()) : ctx.unc().resolveRegionMade(endCall, keep);
  SmallVector<Shared::PendingSix, 8> lost;
  for (size_t i : had) {
    const Shared::PendingSix &e = sh.ruleSixOrigin[i];
    Value *h = railOf(e);
    if (!liveRail(h) || cleaned(h))
      continue;
    if (!liveRail(e.yp.v)) {
      sh.ruleSixCleaned.erase(h);   // the newest link: its image is gone, the recomputed update cleans it
      sh.ruleSixReads.erase(h);
    } else {
      lost.push_back(e);
    }
  }
  auto requeue = [&] {
    for (Shared::PendingSix &e : lost) {
      Value *h = railOf(e);
      sh.ruleSixCleaned.erase(h);
      sh.ruleSixReads.erase(h);
      sh.ruleSixPending.push_back(std::move(e));
    }
    if (!lost.empty())
      ruleSixRetry(ctx);
  };
  if (resolved.empty())
    return requeue();
  SmallSetVector<const Value *, 8> gone;   // found order: it orders the re-lowering below
  for (Value *h : resolved)
    if (auto it = origOf.find(h); it != origOf.end())
      for (const Value *V : it->second)
        gone.insert(V);
  SetVector<Instruction *> redo;
  std::function<void(const Value *)> need = [&](const Value *V) {
    auto *I = const_cast<Instruction *>(dyn_cast<Instruction>(V));
    if (!I || !gone.count(I) || redo.count(I))
      return;
    if (wideView(I) || bus::reloadChainValue(ctx, *I, false)) {
      redo.insert(I);
      return;
    }
    if (!recomputable(I, loads))
      internalError("spine: a region-made rail a later reader needs that is no pure instruction", I);
    for (const Use &u : I->operands())
      need(u.get());
    redo.insert(I);
  };
  for (const Value *V : gone)
    if (liveAfter(V))
      need(V);
  for (Instruction *I : redo) {   // operands first (need inserts them first)
    if (Value *R = wideView(I)) {
      abi::TemplateSpec spec;
      spec.op = "zext";
      spec.w = RailType{Kind::Int, sh.views[I].bits};
      spec.to = RailType{Kind::Int, I->getType()->getIntegerBitWidth()};
      sh.binds.erase(I);   // replaces the region's binding, as lowerInstruction does
      bindOperand(ctx, I, Operand{ctx.emitTemplate(spec, {Operand{R, true}}, nullptr), true});
      continue;
    }
    if (bus::reloadChainValue(ctx, *I))   // the in-place form claims I: its value is its cell's
      continue;
    lowerInstruction(ctx, *I);
    ruleSixAfter(ctx, *I);   // cq-hbydr: the recomputation is uncomputed as anywhere else (rule 6 included)
  }
  requeue();
}

void lowerCall(LoweringContext &ctx, CallBase &CB) {
  using calls::Class;
  Class c = calls::classify(CB, ctx.T, ctx.S);
  // CR rule 14 "No live exit" (ruling 2026-11-02): a noreturn arm of a K-loop runs per trip under that
  // trip's exit flag (loops-cutoff), a quantum predicate taint's control dependence does not see (the arm
  // may post-dominate the loop). A bodiless noreturn callee there is rule 16's abort_i1 on the flag.
  if (c == Class::Classical && shared(ctx).tripFlag && CB.doesNotReturn() && !CB.hasFnAttr(Attribute::ReturnsTwice))
    if (auto *G = dyn_cast<Function>(CB.getCalledOperand()->stripPointerCasts());
        G && G->isDeclaration() && !G->getName().ends_with("longjmp"))
      c = Class::Noreturn;
  auto *CI = dyn_cast<CallInst>(&CB);
  switch (c) {
  case Class::Classical: {
    Instruction *n = copyClassical(ctx, CB);
    if (!CB.getType()->isVoidTy())
      bindOperand(ctx, &CB, Operand{n, false});
    return;
  }
  case Class::Theta: {
    if (!CI)
      internalError("spine: cq_theta through invoke", &CB);
    // cq-s32y: a use of the operand after an in-place rotation reads a copy taken before the Ry.
    // cq-6qum: an uncontrolled rotation of a register state rotates a copy: rule 2's (classical
    // angle) and rule 15's (quantum angle, cq-r9j0) alike.
    bool uncontrolled = ctx.currentPredicate().isTop() && !shared(ctx).tripFlag;
    BasicBlock *thetaBlock = ctx.B().GetInsertBlock();
    Instruction *thetaBefore = ctx.B().GetInsertPoint() == thetaBlock->begin() ? nullptr : &*std::prev(ctx.B().GetInsertPoint());
    std::optional<PendingCopy> pre = beginPreRotation(ctx, *CI, uncontrolled);
    if (isQ(ctx, CI->getArgOperand(1))) {
      // cq-t3rd: under a flag it is rule 10's in-place rotation (rot-cry), a register state as the
      // classical angle's.
      if (ctx.currentFlag())
        shared(ctx).statePreps.insert(CI);
      rot::lowerQuantumAngleTheta(ctx, *CI, ctx.currentFlag());          // rules 11, 15
    } else if (!uncontrolled && !shared(ctx).tripFlag) {
      shared(ctx).statePreps.insert(CI);                                  // a merge of it: cq-gtcn
      rot::lowerControlledTheta(ctx, *CI, nullptr);                       // rule 10; rule 8's bracket (cq-810fs)
    } else if (Value *flag = ctx.currentFlag()) {
      shared(ctx).statePreps.insert(CI);                                  // a merge of it: cq-gtcn
      rot::lowerControlledTheta(ctx, *CI, flag);                          // rule 10
    } else {
      lowerTheta(ctx, *CI);                                               // rule 2
    }
    finishPreRotation(ctx, pre);
    calls::noteMint(ctx, *CI, thetaBlock, thetaBefore);   // rule 19
    return;
  }
  case Class::Measure:
    if (!CI)
      internalError("spine: cq_measure through invoke", &CB);
    lowerMeasure(ctx, *CI);
    return fenv::afterMeasure(ctx, *CI);   // rule 2 collapse of the fenv state (rule 23, cq-tigu)
  case Class::Phi:
    if (!CI)
      internalError("spine: cq_phi through invoke", &CB);
    if (isQ(ctx, CI->getArgOperand(0)))
      return rot::lowerQuantumAnglePhase(ctx, *CI, ctx.currentFlag());   // rule 15
    if (shared(ctx).tripFlag)
      return lowerTripPhase(ctx, *CI);                                   // rules 12, 14 (cq-99f7)
    return lowerPhase(ctx, *CI);                                         // rule 12
  case Class::TapeBegin:
  case Class::TapeEnd: {
    // cq-4xyix (CR rule 5 Tape region, §1.3, BACKEND_ABI §1.16): keep_begin(id) / keep_end() at the marker's position,
    // events of the host execution like rule 17's markers (CQ.h's fences beside them are consumed: isMarkerFence). What
    // lies inside is decided statically (tapeAt): the code between the markers and every `_keep` clone.
    SmallVector<Value *, 1> args;
    if (c == Class::TapeBegin) {
      Operand id = ctx.operand(CB.getArgOperand(0));
      if (id.handle)
        noteUnbuilt("eff-keep: a quantum tape id (CQ.h: a classical int)", &CB);
      args.push_back(id.v);
    }
    ctx.B().CreateCall(abi::declare(ctx.M, abi::CoreSpec{c == Class::TapeBegin ? abi::Core::KeepBegin
                                                                               : abi::Core::KeepEnd}),
                       args);
    return;
  }
  case Class::InvertBegin:
  case Class::InvertEnd:
  {
    if (!CI)
      internalError("spine: a cq_invert marker through invoke", &CB);
    // Rule 17 (2026-11-02, cq-asfn): a marker is a host call executed on every path, at its position in
    // the lowered code; in a quantum arm (or a K-loop trip) the region then holds the arm's controlled
    // gates. A match outside the arm was made a per-depth split of the tail before the final taint
    // (eff-invert splitMarkerPaths).
    bool opened = ctx.unc().invertOpen();
    Shared &sh = shared(ctx);
    // cq-ncv3h (rule 17: no uncompute of a rail allocated before the region inside it): with the walker's live handles,
    // a loop's reverse that nothing reads past the begin runs before it.
    ArrayRef<Value *> live = sh.beginLive ? ArrayRef<Value *>(*sh.beginLive) : ArrayRef<Value *>();
    invert::lowerMarker(ctx, *CI, c == Class::InvertBegin && sh.beginLive ? &live : nullptr);   // rule 17 (§1.3)
    if (c == Class::InvertBegin) {
      sh.regions.emplace_back();   // the registers of the region (owner 2026-11-26)
      return;
    }
    if (!opened || sh.regions.empty())
      return closeRegionRails(ctx, *CI);
    // Rule 17 (owner 2026-11-26): after the end every value of a register's chain is the register's rail; an old
    // value's copy is cleaned inside the region, before the end.
    Shared::RegionFrame fr = std::move(sh.regions.back());
    sh.regions.pop_back();
    for (auto &[V, h] : fr.rebound)
      ctx.rebind(V, {Operand{h, true}});
    Instruction *endCall = &*std::prev(ctx.B().GetInsertPoint());
    // cq-ebdl7: a loop value read inside the region after the loop and after its end (and every merge of it read after the
    // end) is read after the end from a kept copy made right before the end marker.
    if (!fr.copyAtEnd.empty()) {
      SmallVector<const Value *, 4> ws;
      SmallPtrSet<const Value *, 8> seenW;
      SmallVector<const Value *, 4> work(fr.copyAtEnd.begin(), fr.copyAtEnd.end());
      while (!work.empty()) {
        const Value *w = work.pop_back_val();
        if (!seenW.insert(w).second)
          continue;
        ws.push_back(w);
        for (const User *u : w->users())
          if (isa<PHINode>(u))
            work.push_back(u);
      }
      IRBuilderBase::InsertPointGuard g(ctx.B());
      ctx.B().SetInsertPoint(endCall);
      for (const Value *w : ws) {
        auto bi = sh.binds.find(w);
        if (bi == sh.binds.end() || bi->second.size() != 1 || !bi->second.front().handle ||
            none_of(w->users(), [&](const User *u) {
              auto *ui = dyn_cast<Instruction>(u);
              return ui && ui->getFunction() == CI->getFunction() && isPotentiallyReachable(CI, ui);
            }))
          continue;
        Value *r = bi->second.front().v;
        RailType rw = railTypeOf(w->getType());
        CallInst *f = ctx.emitCore(abi::CoreSpec{abi::Core::Alloc, rw},
                                   {Constant::getNullValue(irTypeOf(ctx.M.getContext(), rw))});
        ctx.unc().noteUse(ctx.unc().idOf(r), ctx.emitCore(abi::CoreSpec{abi::Core::Copy, rw}, {r, f}));
        ctx.unc().recordExternal(f, Role::Output);
        ctx.rebind(w, {Operand{f, true}});
      }
    }
    closeRegionRails(ctx, *CI);
    SmallVector<RailId, 2> ids;
    for (Value *cp : fr.copies)
      if (ctx.unc().liveRole(ctx.unc().idOf(cp)))
        ids.push_back(ctx.unc().idOf(cp));
    if (!ids.empty())
      ctx.unc().flushRailsBefore(ids, endCall);
    return;
  }
  case Class::Lift: {
    // Rules 18 and 19: the compiler never inlines (cq-i9wk). A callee reached with a quantum argument is
    // a clone; one reached with none is called as it is (calls::lowerLifted).
    Instruction *before = ctx.B().GetInsertPoint() == ctx.B().GetInsertBlock()->begin()
                              ? nullptr
                              : &*std::prev(ctx.B().GetInsertPoint());
    BasicBlock *startBlock = ctx.B().GetInsertBlock();
    calls::lowerLifted(ctx, CB);
    // cq-ihlt: the rails whose formal the callee measures (rule 2 re-read in the caller).
    return noteCalleeMeasures(ctx, CB, startBlock, before);
  }
  case Class::Indirect: return calls::lowerIndirect(ctx, CB);
  case Class::Signal: return calls::lowerSignal(ctx, CB);
  case Class::Raise: return calls::lowerRaise(ctx, CB);
  case Class::Declared: return calls::lowerDeclared(ctx, CB);
  case Class::Asm: {
    if (invert::isMarkerFence(CB))
      return;   // rule 17: CQ.h's fence beside a cq_invert marker is consumed
    bool q = false;
    for (const Use &u : CB.args())
      q |= isQ(ctx, u.get());
    if (!q && !isQ(ctx, &CB)) {   // an asm with only classical operands stays the asm (rule 27)
      Instruction *n = copyClassical(ctx, CB);
      if (!CB.getType()->isVoidTy())
        bindOperand(ctx, &CB, Operand{n, false});
      return;
    }
    return calls::lowerAsm(ctx, CB);
  }
  case Class::HostEffect: return tape::lowerHostEffect(ctx, CB);
  case Class::Noreturn: {
    tape::lowerNoreturn(ctx, CB);
    // A call that does not return has no result on any execution, but a call site without the attribute keeps the code
    // after it, which reads the result (GLPK's _glp_relax4, a noreturn stub declared from another unit): whatever it
    // reads is a don't-care (rule 16: the program it ends continues uncontrolled), a 0, a |0> seed where it is quantum.
    Type *rt = CB.getType();
    if (rt->isVoidTy() || CB.use_empty() || ctx.bound(&CB))
      return;
    if (!isQ(ctx, &CB))
      return bindOperand(ctx, &CB, Operand{Constant::getNullValue(rt), false});
    if (rt->isAggregateType() || rt->isVectorTy())
      return noteUnbuilt("spine: the composite result of a call that does not return, read after it", &CB);
    RailType w = rt->isPointerTy() ? RailType{Kind::Int, 64} : railTypeOf(rt);
    CallInst *z = ctx.emitCore(abi::CoreSpec{abi::Core::Alloc, w}, {Constant::getNullValue(irTypeOf(ctx.M.getContext(), w))});
    ctx.unc().recordSeed(z);
    return bindOperand(ctx, &CB, Operand{z, true});
  }
  case Class::Alloc:
    // Rule 20 Allocation: a bus-resident object's lifetime markers are dropped.
    if (auto *II = dyn_cast<IntrinsicInst>(&CB); II && II->getIntrinsicID() == Intrinsic::lifetime_start)
      return;
    return bus::lowerAlloc(ctx, CB);
  case Class::Dealloc:
    return;   // rule 16: `free` and a bus-resident object's end of lifetime are nothing
  case Class::Realloc:
    return bus::lowerRealloc(ctx, CB);
  case Class::MemIntrinsic:
    return bus::lowerMemIntrinsic(ctx, cast<MemIntrinsic>(CB));
  case Class::TemplateIntrinsic:
    if (isa<ConstrainedFPIntrinsic>(CB))
      return fenv::lowerConstrained(ctx, CB);   // a non-raising constrained op: the template in its chain's mode
    if (CB.getType()->isVectorTy() || any_of(CB.args(), [](const Use &u) { return u->getType()->isVectorTy(); }))
      return aggr::lowerVectorOp(ctx, CB);   // rule 25: a vector is its lanes
    return lowerOpcode(ctx, CB);
  case Class::LibmIntrinsic: return calls::lowerLifted(ctx, CB);
  case Class::Fenv:
    if (isa<ConstrainedFPIntrinsic>(CB))
      return fenv::lowerConstrained(ctx, CB);
    if (isa<IntrinsicInst>(CB))
      internalError("spine: llvm.get.rounding / llvm.set.rounding in a lowered function (the plugin rewrites them "
                    "as fegetround / fesetround before the final taint, rule 23)",
                    &CB);
    return fenv::lowerFenvCall(ctx, CB);
  case Class::Thread: return conc::lowerThreadCall(ctx, CB);
  case Class::Setjmp: return conc::lowerSetjmp(ctx, CB);
  case Class::Longjmp: return conc::lowerLongjmp(ctx, CB);
  case Class::Varargs: return calls::lowerVarargs(ctx, CB);
  case Class::Atomic: return bus::lowerAtomic(ctx, CB);
  }
  internalError("spine: unknown call class", &CB);
}

} // namespace


namespace {



} // namespace


namespace {

// cq-nzlq (owner ruling 2026-11-02, CR rule 9 / rule 14): whether the copy being emitted now may run on
// an input where the C program does not execute the original: the current block runs under a quantum
// predicate (its arm is linearized, rule 9), the copy is in a loop trip masked by a quantum exit (rule 14
// case 3's trip rail, a K-loop trip of the cutoff, or a classical loop inside either), or the function is
// a clone (rule 18: a _ctl clone runs whenever it is called, the flag 0 included, and a clone with no
// effects is called unconditionally from a quantum arm, its value selected; s5 in tests/spine/probes).
bool speculated(LoweringContext &ctx) {
  Shared &sh = shared(ctx);
  if (!ctx.S.isEntry() || sh.tripFlag || (sh.curPred && !sh.curPred->isTop()))
    return true;
  const Loop *U = ctx.loopUnit();
  if (!U || !sh.cur)
    return false;
  const Instruction *at = sh.cur;
  if (at->getFunction() != U->getHeader()->getParent())
    internalError("spine: the current instruction is outside its loop unit's function", sh.cur);
  // Each loop from U down to the innermost one holding `at`: only rule 14 case 1 runs its trips exactly
  // where C does.
  for (const Loop *L = U; L && L->contains(at->getParent());) {
    if (loops::classify(*L, ctx.T, ctx.S) != loops::Case::ClassicalBound)
      return true;
    const Loop *inner = nullptr;
    for (const Loop *sub : L->getSubLoops())
      if (sub->contains(at->getParent()))
        inner = sub;
    L = inner;
  }
  return false;
}

// cq-nzlq (owner ruling 2026-11-02): an integer division or remainder is the classical arithmetic that
// traps (llvm::isSafeToSpeculativelyExecute is false for it unless the divisor is a constant other than
// 0 and, signed, -1). Copied where C may not run it, it gets a safe divisor: 1 wherever the divisor is 0
// or, signed, the pair is MIN / -1. On every input where C executes it the operands are outside that set
// (else the input has undefined behaviour and is outside the domain), so the value is C's; elsewhere the
// value is never selected into state. Vectors are guarded lane-wise the same way.
void guardSpeculated(LoweringContext &ctx, Instruction *n) {
  unsigned op = n->getOpcode();
  if (op != Instruction::UDiv && op != Instruction::URem && op != Instruction::SDiv && op != Instruction::SRem)
    return;
  if (isSafeToSpeculativelyExecute(n) || !speculated(ctx))
    return;
  IRBuilder<> &B = ctx.B();
  Value *a = n->getOperand(0), *d = n->getOperand(1);
  Type *T = d->getType();
  Value *bad = B.CreateICmpEQ(d, Constant::getNullValue(T), "cq.div0");
  auto *ca = dyn_cast<ConstantInt>(a);
  if ((op == Instruction::SDiv || op == Instruction::SRem) && !(ca && !ca->getValue().isMinSignedValue())) {
    unsigned w = T->getScalarSizeInBits();
    Value *ovf = B.CreateAnd(B.CreateICmpEQ(a, ConstantInt::get(T, APInt::getSignedMinValue(w))),
                             B.CreateICmpEQ(d, Constant::getAllOnesValue(T)), "cq.divovf");
    bad = B.CreateOr(bad, ovf);
  }
  n->setOperand(1, B.CreateSelect(bad, ConstantInt::get(T, 1), d, "cq.safediv"));
}

} // namespace

Instruction *copyClassical(LoweringContext &ctx, Instruction &I) {
  if (isa<PHINode>(I) || I.isTerminator())
    internalError("spine: copyClassical of a phi or terminator (the walker's)", &I);
  Instruction *n = I.clone();
  for (unsigned i = 0; i < n->getNumOperands(); ++i) {
    Value *v = I.getOperand(i);
    if (isa<BasicBlock>(v) || isa<MetadataAsValue>(v))
      continue;
    Operand op = ctx.operand(v);
    if (op.handle)
      internalError("spine: a rail handle reaching a classical instruction", &I);
    n->setOperand(i, op.v);
  }
  guardSpeculated(ctx, n);
  if (auto *ld = dyn_cast<LoadInst>(n))
    bus::totalizeHostLoad(ctx, I, *ld);   // rule 20
  if (!I.getName().empty())
    n->setName(I.getName());
  ctx.B().Insert(n);
  return n;
}


namespace {
void dispatchOne(LoweringContext &ctx, Instruction &I);

// CR rule 17, BACKEND_ABI §1.13: the first instruction the lowering emitted from after `prev` in `bb` (its start when
// nullptr) to the builder's point, when that code holds a flush point (a measurement, a bus store, an effect entry); else
// nullptr. The lowering may have moved on to another block: then the rest of `bb` and that block up to the point.
// cq-4xyix (CR rule 17 Memory): inside a tape region (tape) a bus store is no flush point but a recorded gate.
Instruction *flushPointAt(BasicBlock *bb, Instruction *prev, BasicBlock *nowBB, BasicBlock::iterator now, bool tape) {
  Instruction *first = prev ? prev->getNextNode() : bb->empty() ? nullptr : &bb->front();
  auto flush = [tape](Instruction &X) {
    auto *c = dyn_cast<CallInst>(&X);
    std::optional<abi::CoreSpec> cs =
        c && c->getCalledFunction() ? abi::parseCore(c->getCalledFunction()->getName()) : std::nullopt;
    return cs && (cs->op == abi::Core::Measure || (cs->op == abi::Core::QramStore && !tape) ||
                  cs->op == abi::Core::TapeEffect || cs->op == abi::Core::TapeEffectW);
  };
  bool any = false;
  for (Instruction *X = first; X && !any; X = X->getNextNode()) {
    if (nowBB == bb && X->getIterator() == now)
      break;
    any = flush(*X);
  }
  if (!any && nowBB != bb)
    for (auto it = nowBB->begin(); it != now && !any; ++it)
      any = flush(*it);
  return !any ? nullptr : first ? first : &nowBB->front();
}
}

// Rule 5 Memory: an original instruction that is a memory version change notes the first instruction its lowering
// emitted (a load copy un-copied before that point precedes the change).
void dispatch(LoweringContext &ctx, Instruction &I) {
  ctx.unc().noteSourceBlock(I.getParent());
  if (bus::inPlaceBefore(ctx, I)) {
    bus::inPlaceAfter(ctx, I);   // a form's load: a copy taken after it
    return;   // rule 5: the form is emitted at its store
  }
  IRBuilder<> &B = ctx.B();
  BasicBlock *bb = B.GetInsertBlock();
  Instruction *prev = B.GetInsertPoint() == bb->begin() ? nullptr : &*std::prev(B.GetInsertPoint());
  // CR rule 17: a flush point inside a region, outside loops or in a classically bounded loop's trip (cq-r17 M2: its rails
  // made in the trip's block before the point and read after it are undone before it and made again after it). A trip
  // under a trip predicate (a K-loop, case 3) keeps its own placement (owed).
  auto *marker = dyn_cast<CallBase>(&I);
  bool segment = ctx.unc().invertOpen() && !shared(ctx).tripFlag &&
                 !(marker && (calls::classify(*marker, ctx.T, ctx.S) == calls::Class::InvertBegin ||
                              calls::classify(*marker, ctx.T, ctx.S) == calls::Class::InvertEnd));
  RailId limit = segment ? ctx.unc().railCount() : 0;
  lowerReader(shared(ctx), I, [&] { dispatchOne(ctx, I); });   // cq-1lj5r
  bus::inPlaceAfter(ctx, I);
  if (segment)
    if (Instruction *at = flushPointAt(bb, prev, B.GetInsertBlock(), B.GetInsertPoint(), tapeAt(ctx, &I)))
      closeRegionRails(ctx, I, at, limit);
  if (!bus::versionChange(ctx, I) || bus::notesOwnChange(ctx, I))
    return;
  // Where its code begins, also when the lowering branched away from bb. Nothing emitted: nothing changed.
  Instruction *first = prev ? prev->getNextNode() : bb->empty() ? nullptr : &bb->front();
  if (first)
    ctx.unc().noteVersionChange(first);
}

namespace {
void dispatchOne(LoweringContext &ctx, Instruction &I) {
  if (isa<DbgInfoIntrinsic>(I))
    return;   // debug records carry no semantics; the original values they name are gone
  if (auto *CB = dyn_cast<CallBase>(&I)) {
    if (isa<InvokeInst>(CB) || isa<CallBrInst>(CB))   // terminators: the walker's (emitTerminator)
      internalError("spine: dispatch of an invoke or callbr", &I);
    return lowerCall(ctx, *CB);
  }
  if (isa<PHINode>(I) || I.isTerminator())
    internalError("spine: dispatch of a phi or terminator (the walker's)", &I);

  bool q = (!I.getType()->isVoidTy() && isQ(ctx, &I)) || anyQuantumOperand(ctx, I);
  bool vec = I.getType()->isVectorTy();
  for (const Use &u : I.operands())
    vec |= u->getType()->isVectorTy();

  switch (I.getOpcode()) {
  case Instruction::Alloca:
    if (!ctx.T.hostResident(&I, ctx.S))
      return bus::lowerAlloc(ctx, I);
    bindOperand(ctx, &I, Operand{copyClassical(ctx, I), false});
    return;
  case Instruction::Load:
  case Instruction::Store:
    if (cast<Instruction>(I).isAtomic() && !isa<LoadInst>(I) && !isa<StoreInst>(I))
      internalError("spine: an atomic access that is neither a load nor a store here", &I);
    return lowerMemoryAccess(ctx, I);
  case Instruction::GetElementPtr:
  case Instruction::AddrSpaceCast:
    // Rule 20 Address arithmetic: with nothing tainted the getelementptr stays (a rail measured before it: rule 2).
    if (q && any_of(I.operands(), [&](const Use &u) { return ctx.operand(u.get()).handle; })) {
      bindOperand(ctx, &I, bus::address(ctx, &I, /*access=*/false));
      return;
    }
    bindOperand(ctx, &I, Operand{copyClassical(ctx, I), false});
    return;
  case Instruction::PtrToInt:
  case Instruction::IntToPtr:
    // Rule 21: identities at 64 bits (to or from another width the trunc/zext template).
    if (q && !vec && ctx.operand(I.getOperand(0)).handle &&
        (isa<PtrToIntInst>(I) ? I.getType() : I.getOperand(0)->getType())->isIntegerTy(64)) {
      bindOperand(ctx, &I, ctx.operand(I.getOperand(0)));
      return;
    }
    if (q && !ctx.operand(I.getOperand(0)).handle) {
      bindOperand(ctx, &I, Operand{copyClassical(ctx, I), false});
      return;
    }
    break;
  case Instruction::ExtractValue:
    if (q)
      return aggr::lowerExtractValue(ctx, cast<ExtractValueInst>(I));
    break;
  case Instruction::InsertValue:
    if (q)
      return aggr::lowerInsertValue(ctx, cast<InsertValueInst>(I));
    break;
  case Instruction::AtomicRMW:
  case Instruction::AtomicCmpXchg:
    return bus::lowerAtomic(ctx, I);
  case Instruction::Fence:
    break;   // single-thread collapse keeps a classical fence as it is (rule 24)
  case Instruction::VAArg:
    if (q)
      return calls::lowerVarargs(ctx, I);
    break;
  case Instruction::Select:
    if (q) {
      auto &sel = cast<SelectInst>(I);
      // Rules 25, 26 (cq-oa67): a vector, struct or array select merges lane by lane / field by field.
      if (sel.getType()->isVectorTy() || sel.getType()->isAggregateType())
        return aggr::lowerVectorOp(ctx, I);
      if (onlyFactoredConditions(ctx, I))
        return;
      if (lowerFlagSelect(ctx, sel))
        return;
      // A classical condition with a quantum arm: pred's lowerSelect emits a classical select over
      // the handles (rule 9 at a58c3a4).
      if (!isQ(ctx, sel.getCondition()) && lowerLogicalSelect(ctx, sel))
        return;
      bindOperand(ctx, &I, Operand{lowerSelect(ctx, sel), true});
      return;
    }
    break;
  case Instruction::And:
  case Instruction::Or:
  case Instruction::Xor:
    if (q && onlyFactoredConditions(ctx, I))
      return;
    break;
  case Instruction::LandingPad:
  case Instruction::CleanupPad:
  case Instruction::CatchPad:
    internalError("spine: an exception handling pad (landingpad, cleanuppad, catchpad): IR the pinned "
                  "pipeline cannot emit (CR §0, rule 25)",
                  &I);
  default:
    break;
  }

  if (q && vec)
    return aggr::lowerVectorOp(ctx, I);
  if (q && lowerNarrow(ctx, I))
    return;   // rule 3: a view of a narrow register (Views.cpp, cq-su3p)
  if (q)
    return lowerOpcode(ctx, I);
  Instruction *n = copyClassical(ctx, I);
  if (!I.getType()->isVoidTy())
    bindOperand(ctx, &I, Operand{n, false});
}
} // namespace

} // namespace cq::spine

namespace cq {

void lowerInstruction(LoweringContext &ctx, Instruction &I) { lowerInstruction(ctx, I, nullptr); }

void lowerConditionAsData(LoweringContext &ctx, Instruction &I) {
  if (!I.getType()->isIntegerTy(1) || !spine::isQ(ctx, &I))
    internalError("spine: lowerConditionAsData of a value that is not a quantum i1", &I);
  spine::Shared &sh = spine::shared(ctx);
  bool saved = sh.conditionAsData;
  sh.conditionAsData = true;
  lowerInstruction(ctx, I, nullptr);
  sh.conditionAsData = saved;
}

void lowerInstruction(LoweringContext &ctx, Instruction &I, Value *tripFlag) {
  lowerInstruction(ctx, I, tripFlag, nullptr);
}

void lowerInstruction(LoweringContext &ctx, Instruction &I, Value *tripFlag, const Pred *seedPred) {
  if (isa<PHINode>(I) || I.isTerminator())
    internalError("spine: lowerInstruction of a phi or terminator", &I);
  if (tripFlag && !tripFlag->getType()->isIntegerTy(32))
    internalError("spine: lowerInstruction under a trip flag that is not a rail handle", tripFlag);
  spine::Shared &sh = spine::shared(ctx);
  const Instruction *savedCur = sh.cur;
  std::optional<Pred> savedPred = sh.curPred;
  Value *savedTrip = sh.tripFlag, *savedConj = sh.tripConj;
  const Pred *savedSeed = sh.tripSeedPred;
  sh.tripSeedPred = seedPred;
  sh.cur = &I;
  sh.curPred = ctx.preds().block(I.getParent()).quantumPart(ctx.T, ctx.S);
  sh.tripFlag = tripFlag;
  sh.tripConj = nullptr;
  // cq-lx8f: a rule-14 trip re-lowers code (the region form's header test region, before the loop and in
  // the trip), so I may already be bound (to the earlier lowering's rails). The new lowering replaces that binding; the old rails stay recorded in Uncompute (records
  // are keyed by rail, not by original value) and are torn down by the spine like any other.
  sh.binds.erase(&I);
  spine::dispatch(ctx, I);
  sh.cur = savedCur;
  sh.curPred = savedPred;
  sh.tripFlag = savedTrip;
  sh.tripConj = savedConj;
  sh.tripSeedPred = savedSeed;
}

} // namespace cq
