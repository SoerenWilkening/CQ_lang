// Rule 5 In-place form and its Readers clause (with rules 2, 4, 6 "a memory cell", 10; ABI §1.10 Undo 2).
//
//   y = load p; y_1 = g_1(y, ...); ...; y' = g_n(y_{n-1}, ...); store y', p
//
// on one SSA pointer with no memory version change between, each g_i a cq_theta of the previous value or a rule-6
// bijection in it, is: h = alloc(0); swap(p, h); the steps on h; swap(p, y'); free. Width casts: trunc (nuw or a range
// fact), the steps at the narrow width, zext, store. Readers: y may be the value forwarded from the preceding store.
//
// The plan is one per lowered body: the form's load and steps emit nothing where the walker meets them
// (inPlaceBefore), and the form is emitted at the store's position. Its rails are no business of Uncompute: nothing of
// the form outlives its second swap. The readers of its operands are the IR uses of the raw calls.
//
// The form is an optimisation of the general load, steps, kept store: a shape its conditions do not cover is not matched
// and the store lowers as a kept store (rule 5's last sentence). Not matched: a store that runs again without its load,
// or a step that runs again without the store (the store itself is the change between the load and the store); a step
// computed before the preceding store (the interval runs from that store); a forwarded y whose store does not cover the
// cell or, at a width cast, whose high bits a change of the interval may have written; a value at or after a cq_theta
// with a reader before the store when a bus access or a change lies between that value and the store (the reader needs
// the swap-in there, and the form may not run before that access).
#include "BusInternal.h"

#include "cq/Abi.h"
#include "cq/Order.h"
#include "cq/Predicate.h"
#include "../spine/SpineInternal.h"
#include "llvm/ADT/DenseMap.h"
#include "llvm/ADT/DenseSet.h"
#include "llvm/ADT/MapVector.h"
#include "llvm/ADT/SetVector.h"
#include "llvm/ADT/SmallPtrSet.h"
#include "llvm/Analysis/CFG.h"
#include "llvm/Analysis/ValueTracking.h"
#include "llvm/IR/CFG.h"
#include "llvm/IR/ConstantRange.h"
#include "llvm/IR/Constants.h"
#include "llvm/IR/InstIterator.h"
#include "llvm/IR/IntrinsicInst.h"
#include "llvm/IR/Metadata.h"
#include "llvm/IR/PatternMatch.h"
#include "llvm/IR/ValueHandle.h"
#include "llvm/Support/ErrorHandling.h"
#include "llvm/Support/raw_ostream.h"

#include <memory>

using namespace llvm;
using namespace llvm::PatternMatch;

namespace cq::bus {

namespace {

bool isTheta(const Value *v) {
  auto *c = dyn_cast<CallInst>(v);
  const Function *G = c ? c->getCalledFunction() : nullptr;
  return G && G->isDeclaration() && G->getName().starts_with("cq_theta_") && c->arg_size() == 2;
}

// Does a path from S reach the reader I of v while I still reads the instance of v that S's run saw? A path through v's
// definition makes v again (a later trip of a loop: rules 5, 14, cq-ghz2x), so it does not count; a phi reader may read v
// across a back edge and always counts.
bool reachesReader(const Instruction *S, const Instruction *I, const Value *v) {
  auto *D = dyn_cast<Instruction>(v);
  if (!D || isa<PHINode>(I))
    return isPotentiallyReachable(S, I);
  const BasicBlock *DB = D->getParent(), *IB = I->getParent();
  if (S->getParent() == IB && S->comesBefore(I))
    return true;
  SmallPtrSet<const BasicBlock *, 16> seen;
  SmallVector<const BasicBlock *, 16> work(succ_begin(S->getParent()), succ_end(S->getParent()));
  while (!work.empty()) {
    const BasicBlock *b = work.pop_back_val();
    if (!seen.insert(b).second)
      continue;
    if (b == DB) {
      if (IB == DB && I->comesBefore(D))
        return true;
      continue;
    }
    if (b == IB)
      return true;
    work.append(succ_begin(b), succ_end(b));
  }
  return false;
}

bool range01(const LoadInst &L) {
  MDNode *md = L.getMetadata(LLVMContext::MD_range);
  if (!md || !L.getType()->isIntegerTy())
    return false;
  ConstantRange r = getConstantRangeFromMetadata(*md);
  return !r.isWrappedSet() && r.getUnsignedMax().ule(1);
}

// Width casts: the high bits above `bits` of L's value are 0 by a range fact.
bool highBitsZero(const LoadInst &L, unsigned bits) {
  MDNode *md = L.getMetadata(LLVMContext::MD_range);
  if (!md || !L.getType()->isIntegerTy())
    return false;
  ConstantRange r = getConstantRangeFromMetadata(*md);
  return !r.isWrappedSet() && r.getUnsignedMax().getActiveBits() <= bits;
}

// One rule-6 update of the previous value: its template, and the other operand. op empty: the previous value itself (a
// select's arm).
struct Update {
  const char *op = nullptr;
  const Value *z = nullptr;   // nullptr: unary. fsh*: the shift amount
  bool yFirst = true;         // sub: y - z or z - y
};

struct Step {
  enum Kind { Theta, Single, Choice } kind = Single;
  const Value *def = nullptr;     // the value this step defines (the atomicrmw for rule 4's)
  const CallInst *theta = nullptr;
  Update a, b;                    // Single: a. Choice: cond ? a : b
  const Value *cond = nullptr;
  SmallVector<const Instruction *, 2> arms;   // a Choice's arm instructions, read by the select only
  const Value *prev = nullptr;    // the operand the step is a bijection in
};

struct Form {
  StoreInst *S = nullptr;
  const Value *ptr = nullptr;
  Type *U = nullptr, *T = nullptr;      // the form's width; the cell's access type
  const LoadInst *L = nullptr;
  const Instruction *trunc = nullptr, *zext = nullptr;
  const StoreInst *Prev = nullptr;      // Readers: y is the value forwarded from this store
  const Value *y = nullptr;             // the value at width U the first step reads
  SmallVector<Step, 4> steps;           // first to last
  SmallVector<const Instruction *, 2> changes;   // Readers: the changes of the interval from Prev to S
  // Part ends: a step index at or after the first cq_theta whose value has another reader (the last step's included).
  SmallVector<unsigned, 2> ends;
  int normalUpTo = -1;                  // steps[0..normalUpTo] lowered at their own position and recomputed in the form
  bool atStep = false;                  // matchCellChain: one step, emitted at its own position; S is no store
  // State of the walk, Readers only:
  Value *d = nullptr;                   // the classical disjointness test; nullptr: the constant 0 (the copy)
  Value *copy = nullptr;                // y's copy: a load, or a classical phi with a poison incoming when d
  Operand copyAddr{nullptr, false};
  Value *copyCtl = nullptr;
  bool copied = false;
  unsigned emitted = 0;                 // steps already emitted
};

struct Plan {
  WeakVH out;
  const Function *orig = nullptr;
  std::vector<std::unique_ptr<Form>> forms;
  DenseMap<const StoreInst *, Form *> ofStore;
  DenseSet<const Instruction *> claimed;
  DenseMap<const Instruction *, std::pair<Form *, unsigned>> earlyAt;   // emit the part ending at this step here
  DenseMap<const Instruction *, SmallVector<Form *, 1>> copyBefore, copyAfter;
  DenseSet<const Instruction *> chainMembers;   // matchCellChain's values: the cell carries them
  // Same cell: before this reader, a plain load of the cell (pointer) binds the chain value, in order.
  DenseMap<const Instruction *, SmallVector<std::pair<const Instruction *, const Value *>, 1>> loadAt;
};

thread_local DenseMap<const Function *, std::unique_ptr<Plan>> plans;

// -------------------------------------------------------------------------------------------------------------------
// The matcher.

// Every instruction satisfying `pred` on a path from `from` to `to`, both excluded.
template <typename P>
void scanBetween(const Instruction &from, const Instruction &to, P pred, SmallVectorImpl<const Instruction *> &out) {
  const BasicBlock *FB = from.getParent(), *TB = to.getParent();
  auto scan = [&](BasicBlock::const_iterator a, BasicBlock::const_iterator b) {
    for (; a != b; ++a)
      if (&*a != &to && pred(*a))
        out.push_back(&*a);
  };
  if (FB == TB && cq::comesBefore(&from, &to)) {
    scan(std::next(from.getIterator()), to.getIterator());
    return;
  }
  scan(std::next(from.getIterator()), FB->end());
  scan(TB->begin(), to.getIterator());
  SmallSetVector<const BasicBlock *, 16> fwd;   // found order: the blocks' instructions come out in it
  SmallPtrSet<const BasicBlock *, 16> back;
  SmallVector<const BasicBlock *, 16> w{FB};
  while (!w.empty())
    for (const BasicBlock *s : successors(w.pop_back_val()))
      if (s != FB && s != TB && fwd.insert(s))
        w.push_back(s);
  w.push_back(TB);
  while (!w.empty())
    for (const BasicBlock *p : predecessors(w.pop_back_val()))
      if (p != FB && p != TB && back.insert(p).second)
        w.push_back(p);
  for (const BasicBlock *b : fwd)
    if (back.count(b))
      scan(b->begin(), b->end());
}

// Every memory version change of the original function on a path from `from` to `to`, both excluded.
void changesBetween(LoweringContext &ctx, const Instruction &from, const Instruction &to,
                    SmallVectorImpl<const Instruction *> &out) {
  scanBetween(from, to, [&](const Instruction &I) { return versionChange(ctx, I); }, out);
}

// A bus access of the original function: a version change, a bus load, a call that may read memory.
bool busAccess(LoweringContext &ctx, const Instruction &I) {
  if (versionChange(ctx, I))
    return true;
  if (auto *L = dyn_cast<LoadInst>(&I))
    return !hostAccess(ctx, *L);
  auto *CB = dyn_cast<CallBase>(&I);
  if (!CB || isSurfaceCall(*CB))
    return false;
  if (auto *II = dyn_cast<IntrinsicInst>(CB); II && II->isAssumeLikeIntrinsic())
    return false;
  return CB->mayReadFromMemory();
}

// A path from `from` back to `from` that does not pass `stop`: what is in `from` runs again without what is in `stop`.
bool cycleAvoiding(const BasicBlock *from, const BasicBlock *stop) {
  if (from == stop)
    return false;
  SmallPtrSet<const BasicBlock *, 16> seen;
  SmallVector<const BasicBlock *, 16> w{from};
  while (!w.empty())
    for (const BasicBlock *s : successors(w.pop_back_val())) {
      if (s == from)
        return true;
      if (s != stop && seen.insert(s).second)
        w.push_back(s);
    }
  return false;
}

// The preceding store to `ptr` on every path that reaches S: back through S's block and its dominators, never past a loop
// header (a store of the loop runs again before S). A store to `ptr` in between is a change of the interval (Readers).
const StoreInst *precedingStore(const StoreInst &S, const Value *ptr, DominatorTree &DT) {
  const Instruction *at = S.getPrevNode();
  const BasicBlock *bb = S.getParent();
  while (true) {
    for (; at; at = at->getPrevNode())
      if (auto *P = dyn_cast<StoreInst>(at); P && P->getPointerOperand() == ptr)
        return P->isVolatile() ? nullptr : P;
    if (any_of(predecessors(bb), [&](const BasicBlock *p) { return DT.dominates(bb, p); }))
      return nullptr;
    DomTreeNode *up = DT.getNode(bb) ? DT.getNode(bb)->getIDom() : nullptr;
    if (!up)
      return nullptr;
    bb = up->getBlock();
    at = bb->getTerminator();
  }
}

// Rule 5 Same cell: one SSA pointer, or getelementptrs of one source type with the same indices over the same cell.
bool sameCell(const Value *a, const Value *b) {
  if (a == b)
    return true;
  auto *ga = dyn_cast<GEPOperator>(a), *gb = dyn_cast<GEPOperator>(b);
  if (!ga || !gb || ga->getSourceElementType() != gb->getSourceElementType() ||
      ga->getNumOperands() != gb->getNumOperands())
    return false;
  for (unsigned i = 1; i < ga->getNumOperands(); ++i)
    if (ga->getOperand(i) != gb->getOperand(i))
      return false;
  return sameCell(ga->getPointerOperand(), gb->getPointerOperand());
}

// Rule 5 Distinct cells (owner 2026-12-01): one SSA base value, constant byte offsets, [off, off + size) disjoint. The
// only compile-time distinction of cells: no alias analysis, no other base.
bool distinctCells(const Value *p, uint64_t Sp, const Value *q, uint64_t Sq, const DataLayout &DL) {
  auto base = [&](const Value *v, int64_t &off) {
    off = 0;
    while (auto *g = dyn_cast<GEPOperator>(v)) {
      APInt o(DL.getIndexTypeSizeInBits(g->getType()), 0);
      if (!g->accumulateConstantOffset(DL, o) || o.getSignificantBits() > 48)
        return static_cast<const Value *>(nullptr);
      off += o.getSExtValue();
      v = g->getPointerOperand();
    }
    return v;
  };
  int64_t a, b;
  const Value *bp = base(p, a), *bq = base(q, b);
  return bp && bp == bq && (a + int64_t(Sp) <= b || b + int64_t(Sq) <= a);
}

// A change that writes a cell distinct from q's (Sq bytes) only: a plain store.
bool changesOnlyDistinct(const Instruction &I, const Value *q, uint64_t Sq) {
  auto *St = dyn_cast<StoreInst>(&I);
  if (!St || St->isVolatile())
    return false;
  const DataLayout &DL = St->getDataLayout();
  return distinctCells(St->getPointerOperand(), DL.getTypeStoreSize(St->getValueOperand()->getType()), q, Sq, DL);
}

// Does the store's value `stored` (of type T) hold v (at width U)?
bool holds(const Value *stored, const Value *v) {
  if (stored == v)
    return true;
  if (auto *z = dyn_cast<ZExtInst>(stored); z && z->getOperand(0) == v)
    return true;
  auto *a = dyn_cast<ConstantInt>(stored), *b = dyn_cast<ConstantInt>(v);
  return a && b && a->getBitWidth() >= b->getBitWidth() && a->getValue() == b->getValue().zext(a->getBitWidth());
}

// `v` reads a value of `set`, through instructions.
bool readsAny(const Value *v, const SmallPtrSetImpl<const Value *> &set, SmallPtrSetImpl<const Value *> &seen) {
  if (set.count(v))
    return true;
  auto *I = dyn_cast<Instruction>(v);
  if (!I || !seen.insert(I).second)
    return false;
  return any_of(I->operands(), [&](const Use &u) { return readsAny(u.get(), set, seen); });
}

// The rule-6 update of `y` that I is (rule 6's list), else no op.
Update updateOf(const Instruction &I, const Value *y) {
  Update u;
  const Value *a = nullptr, *b = nullptr;
  if (auto *bo = dyn_cast<BinaryOperator>(&I); bo && bo->getType()->isIntegerTy()) {
    a = bo->getOperand(0);
    b = bo->getOperand(1);
    if (a == b || (a != y && b != y))
      return u;
    const Value *z = a == y ? b : a;
    switch (bo->getOpcode()) {
    case Instruction::Add: u.op = "add"; break;
    case Instruction::Xor: u.op = "xor"; break;
    case Instruction::Sub:
      u.op = "sub";
      u.yFirst = a == y;
      break;
    case Instruction::Mul: {
      auto *k = dyn_cast<ConstantInt>(z);
      if (!k || !k->getValue()[0])
        return Update{};
      u.op = "mul";
      break;
    }
    default:
      return Update{};
    }
    u.z = z;
    return u;
  }
  if (auto *un = dyn_cast<UnaryOperator>(&I); un && un->getOpcode() == Instruction::FNeg && un->getOperand(0) == y) {
    u.op = "fneg";
    return u;
  }
  if (auto *II = dyn_cast<IntrinsicInst>(&I)) {
    Intrinsic::ID id = II->getIntrinsicID();
    if ((id == Intrinsic::bswap || id == Intrinsic::bitreverse) && II->getArgOperand(0) == y) {
      u.op = id == Intrinsic::bswap ? "bswap" : "bitreverse";
      return u;
    }
    if ((id == Intrinsic::fshl || id == Intrinsic::fshr) && II->getArgOperand(0) == y && II->getArgOperand(1) == y) {
      u.op = id == Intrinsic::fshl ? "fshl" : "fshr";
      u.z = II->getArgOperand(2);
      return u;
    }
  }
  return u;
}

// The operands a step instruction may be a bijection in.
void candidates(const Instruction &I, SmallVectorImpl<const Value *> &out) {
  if (isTheta(&I)) {
    out.push_back(cast<CallInst>(I).getArgOperand(0));
    return;
  }
  if (isa<BinaryOperator>(I)) {
    out.push_back(I.getOperand(0));
    out.push_back(I.getOperand(1));
    return;
  }
  if (auto *un = dyn_cast<UnaryOperator>(&I)) {
    out.push_back(un->getOperand(0));
    return;
  }
  if (auto *II = dyn_cast<IntrinsicInst>(&I))
    if (II->arg_size() >= 1)
      out.push_back(II->getArgOperand(0));
}

struct Matcher {
  LoweringContext &ctx;
  StoreInst &S;
  Form &F;
  const Value *ptr;
  const StoreInst *prevStore;
  Type *U;   // the form's width

  // Is v where the form starts? (the load, a trunc of it, or a forwarded value)
  bool start(const Value *v) {
    // Readers: the preceding store wrote every cell of the access (Width casts: the high bits it wrote are 0, holds).
    const DataLayout &DL = S.getDataLayout();
    if (prevStore && v->getType() == U &&
        DL.getTypeStoreSize(prevStore->getValueOperand()->getType()) >= DL.getTypeStoreSize(F.T) &&
        holds(prevStore->getValueOperand(), v)) {
      F.Prev = prevStore;
      F.y = v;
      return true;
    }
    auto *tr = dyn_cast<TruncInst>(v);
    const Value *base = tr ? tr->getOperand(0) : v;
    auto *L = dyn_cast<LoadInst>(base);
    if (!L || !sameCell(L->getPointerOperand(), ptr) || L->isVolatile() || L->getType() != F.T || hostAccess(ctx, *L))
      return false;
    if (!tr && F.T != U)
      return false;
    if (tr && (tr->getType() != U || !(tr->hasNoUnsignedWrap() || highBitsZero(*L, U->getIntegerBitWidth()))))
      return false;
    F.L = L;
    F.trunc = tr;
    F.y = v;
    return true;
  }

  // Walks back from v; on success F.y is set and steps are appended first to last.
  bool chain(const Value *v, unsigned depth) {
    if (depth > 64)
      return false;
    if (start(v) && depth > 0)
      return true;
    F.Prev = nullptr;
    F.L = nullptr;
    F.trunc = nullptr;
    F.y = nullptr;
    auto *I = dyn_cast<Instruction>(v);
    if (!I)
      return false;
    if (auto *sel = dyn_cast<SelectInst>(I))
      return choice(*sel, depth);
    SmallVector<const Value *, 2> cand;
    candidates(*I, cand);
    for (const Value *y : cand) {
      Step st;
      st.def = I;
      st.prev = y;
      if (isTheta(I)) {
        st.kind = Step::Theta;
        st.theta = cast<CallInst>(I);
      } else {
        st.a = updateOf(*I, y);
        if (!st.a.op || isa<Constant>(y))
          continue;
      }
      if (!chain(y, depth + 1))
        continue;
      F.steps.push_back(st);
      return true;
    }
    return false;
  }

  // Rule 6: a select whose arms are updates of y or y itself, its condition not reading y.
  bool choice(const SelectInst &sel, unsigned depth) {
    const Value *arms[2] = {sel.getTrueValue(), sel.getFalseValue()};
    SmallVector<const Value *, 2> cand;
    for (const Value *a : arms)
      if (auto *ai = dyn_cast<Instruction>(a))
        candidates(*ai, cand);
    for (const Value *y : cand) {
      Step st;
      st.kind = Step::Choice;
      st.def = &sel;
      st.prev = y;
      st.cond = sel.getCondition();
      bool ok = true;
      Update *slots[2] = {&st.a, &st.b};
      bool anyUpdate = false;
      for (unsigned i = 0; i < 2 && ok; ++i) {
        if (arms[i] == y)
          continue;   // op stays null: y itself
        auto *ai = dyn_cast<Instruction>(arms[i]);
        if (!ai || isTheta(ai) || !ai->hasOneUse()) {
          ok = false;
          break;
        }
        *slots[i] = updateOf(*ai, y);
        ok = slots[i]->op != nullptr;
        st.arms.push_back(ai);
        anyUpdate = true;
      }
      if (!ok || !anyUpdate || !chain(y, depth + 1))
        continue;
      F.steps.push_back(st);
      return true;
    }
    return false;
  }

  // `zext (icmp ne x, y)` of a _Bool cell's load: the step xor_i1 at width i1.
  bool boolXor(const ICmpInst &cmp) {
    const Value *a = cmp.getOperand(0), *b = cmp.getOperand(1);
    for (auto [l, z] : {std::pair{a, b}, std::pair{b, a}}) {
      auto *L = dyn_cast<LoadInst>(l);
      if (!L || !sameCell(L->getPointerOperand(), ptr) || L->getType() != F.T || L->isVolatile() || !range01(*L) ||
          hostAccess(ctx, *L))
        continue;
      // x != z is x ^ z only for z in {0, 1} (cq-8dhs6)
      if (computeKnownBits(z, ctx.M.getDataLayout()).countMaxActiveBits() > 1)
        continue;
      Step st;
      st.def = &cmp;
      st.prev = L;
      st.a.op = "xor";
      st.a.z = z;
      F.L = L;
      F.y = L;
      F.steps.push_back(st);
      return true;
    }
    return false;
  }

  bool run() {
    const Value *v = S.getValueOperand();
    if (auto *z = dyn_cast<ZExtInst>(v)) {
      if (!z->getSrcTy()->isIntegerTy() || !F.T->isIntegerTy())
        return false;
      U = z->getSrcTy();
      F.zext = z;
      v = z->getOperand(0);
      if (auto *cmp = dyn_cast<ICmpInst>(v); cmp && cmp->getPredicate() == CmpInst::ICMP_NE && U->isIntegerTy(1) &&
                                             !cmp->getOperand(0)->getType()->isIntegerTy(1) &&
                                             cmp->getOperand(0)->getType() == F.T)
        return boolXor(*cmp);
    }
    return chain(v, 0) && !F.steps.empty();
  }
};

// What the steps read besides the chain: the other operands must not read y (rule 6: a bijection for every value of
// the other operands, the condition not reading y).
bool bijectionsHold(const Form &F) {
  SmallPtrSet<const Value *, 8> chain;
  if (F.L)
    chain.insert(F.L);
  if (F.trunc)
    chain.insert(F.trunc);
  if (!isa<Constant>(F.y))
    chain.insert(F.y);
  for (const Step &st : F.steps) {
    SmallVector<const Value *, 4> others;
    if (st.kind == Step::Theta)
      others.push_back(st.theta->getArgOperand(1));
    if (st.a.z)
      others.push_back(st.a.z);
    if (st.b.z)
      others.push_back(st.b.z);
    if (st.cond)
      others.push_back(st.cond);
    for (const Value *o : others) {
      SmallPtrSet<const Value *, 16> seen;
      if (readsAny(o, chain, seen))
        return false;
    }
    chain.insert(st.def);
  }
  return true;
}

bool samePred(const Pred &a, const Pred &b) { return (a & !b).isBottom() && (b & !a).isBottom(); }

std::unique_ptr<Form> matchStore(LoweringContext &ctx, StoreInst &S) {
  if (S.isVolatile() || hostAccess(ctx, S) || !spine::isQ(ctx, S.getValueOperand()))
    return nullptr;
  Type *T = S.getValueOperand()->getType();
  if (!(T->isIntegerTy() || T->isFloatingPointTy()))
    return nullptr;
  auto F = std::make_unique<Form>();
  F->S = &S;
  F->ptr = S.getPointerOperand();
  F->T = T;
  Matcher m{ctx, S, *F, F->ptr, precedingStore(S, F->ptr, spine::shared(ctx).dt(*S.getFunction())), T};
  if (!m.run())
    return nullptr;
  F->U = m.U;
  if (!bijectionsHold(*F))
    return nullptr;
  // A cq_theta step fires where the store does (rule 10: the gate is the form's, under the store's predicate).
  const Pred &sp = ctx.preds().block(S.getParent());
  for (const Step &st : F->steps)
    if (st.theta && !samePred(ctx.preds().block(st.theta->getParent()), sp))
      return nullptr;
  // One execution of the store is one of the form: a step that runs again without it is several updates.
  for (const Step &st : F->steps)
    if (auto *def = dyn_cast<Instruction>(st.def); def && cycleAvoiding(def->getParent(), S.getParent()))
      return nullptr;
  if (F->L) {
    // The store itself is a version change between the load and its next execution.
    if (cycleAvoiding(S.getParent(), F->L->getParent()))
      return nullptr;
    // Readers: the changes between the load and the store take the test d as from a preceding store.
    changesBetween(ctx, *F->L, S, F->changes);
    const DataLayout &DL = S.getDataLayout();
    if (!F->changes.empty() && DL.getTypeStoreSize(F->U) < DL.getTypeStoreSize(F->T))
      return nullptr;
  } else {
    // The interval runs from the preceding store: a step computed before it is not in the interval.
    auto *first = dyn_cast<Instruction>(F->steps.front().def);
    if (!first || !spine::shared(ctx).dt(*S.getFunction()).dominates(F->Prev, first))
      return nullptr;
    changesBetween(ctx, *F->Prev, S, F->changes);
    // Width casts: the high bits stay in the cells only while they are known 0; a change may have written them.
    const DataLayout &DL = S.getDataLayout();
    if (!F->changes.empty() && DL.getTypeStoreSize(F->U) < DL.getTypeStoreSize(F->T))
      return nullptr;
  }
  return F;
}

// S dominates the reader (a phi's: the edge).
bool afterStore(LoweringContext &ctx, const StoreInst &S, const Use &U) {
  DominatorTree &DT = spine::shared(ctx).dt(*S.getFunction());
  auto *I = cast<Instruction>(U.getUser());
  if (auto *P = dyn_cast<PHINode>(I))
    return DT.dominates(&S, P->getIncomingBlock(U)->getTerminator());
  return DT.dominates(&S, I);
}

// A value at or after a cq_theta step with a reader before the store ends its form at that step (Readers): the form then
// runs at the step, which is only the store's position when nothing between them sees the cell.
bool needsSwapInTooEarly(LoweringContext &ctx, const Form &F) {
  const unsigned n = F.steps.size();
  bool theta = false;
  for (unsigned i = 0; i < n; ++i) {
    theta |= F.steps[i].kind == Step::Theta;
    if (!theta)
      continue;
    const Value *def = F.steps[i].def;
    const User *next = i + 1 < n ? cast<User>(F.steps[i + 1].def) : (F.zext ? cast<User>(F.zext) : cast<User>(F.S));
    auto reads = [&](const Use &u) {
      const User *x = u.getUser();
      if (x == next || x == F.S || (i + 1 < n && is_contained(F.steps[i + 1].arms, dyn_cast<Instruction>(x))))
        return false;
      return !afterStore(ctx, *F.S, u);
    };
    bool before = any_of(def->uses(), reads);
    if (i + 1 == n && F.zext)
      before |= any_of(F.zext->uses(), reads);
    if (!before)
      continue;
    if (!F.changes.empty())
      return true;
    auto *at = dyn_cast<Instruction>(def);
    if (!at)
      return true;
    SmallVector<const Instruction *, 2> bus;
    scanBetween(*at, *F.S, [&](const Instruction &I) { return busAccess(ctx, I); }, bus);
    if (!bus.empty())
      return true;
  }
  return false;
}

// Rule 5 Same cell, through merges: the values that hold the cell's content from its loads to the store. A load of the
// cell, a trunc (nuw) or zext view of such a value, a cq_theta or rule-6 update of one (a step: its gate on the cell at
// its own position), and a phi of such values (a phi of pointers in the same block names each edge's cell): -O1 sinks
// the arms' stores into a join, and LICM carries a promoted cell through a loop. The store of such a value to its cell
// is no store. The chain may start at the value a preceding store wrote to the cell (Readers: its own lowering is that
// store's). The chain is one register on every path (no step and no change of the cell between a value and its reader;
// a load is none, nor a change of a distinct cell) and every path from a value reaches a reader. Another reader of a
// chain value reads one plain load of the cell taken at the first such reader.
struct CellChain {
  LoweringContext &ctx;
  const StoreInst &S;
  Type *T;
  MapVector<const Instruction *, const Value *> cellOf;   // member -> its cell's pointer, in discovery order
  SmallVector<std::pair<const Instruction *, Step>, 4> steps;
  DenseMap<const Instruction *, const StoreInst *> start{};   // a member a preceding store wrote: the chain starts there

  bool visit(const Value *x, const Value *q) {
    auto *I = dyn_cast<Instruction>(x);
    if (!I)
      return false;
    if (auto it = cellOf.find(I); it != cellOf.end())
      return sameCell(it->second, q);
    cellOf[I] = q;
    if (I->getType() == T)
      for (const User *u : I->users())
        if (auto *St = dyn_cast<StoreInst>(u); St && St != &S && St->getValueOperand() == I && !St->isVolatile() &&
                                               !hostAccess(ctx, *St) && sameCell(St->getPointerOperand(), q)) {
          start[I] = St;
          return true;
        }
    // `zext (icmp ne y, z)` of a _Bool cell, y and z in {0, 1}: the step xor_i1 (rule 5 Width casts).
    if (auto *cmp = dyn_cast<ICmpInst>(I); cmp && cmp->getPredicate() == CmpInst::ICMP_NE &&
                                           cmp->getOperand(0)->getType() == T && T->isIntegerTy()) {
      const DataLayout &DL = ctx.M.getDataLayout();
      auto bit = [&](const Value *v) { return computeKnownBits(v, DL).countMaxActiveBits() <= 1; };
      const Value *a = cmp->getOperand(0), *b = cmp->getOperand(1);
      for (auto [y, z] : {std::pair{a, b}, std::pair{b, a}}) {
        if (!isa<Instruction>(y) || !bit(y) || !bit(z))
          continue;
        Step st;
        st.def = I;
        st.prev = y;
        st.a.op = "xor";
        st.a.z = z;
        size_t nm = cellOf.size(), ns = steps.size();
        steps.push_back({I, st});
        if (visit(y, q))
          return true;
        rollback(nm, ns);
      }
      return false;
    }
    if (auto *L = dyn_cast<LoadInst>(I))
      return L->getType() == T && !L->isVolatile() && !hostAccess(ctx, *L) && sameCell(L->getPointerOperand(), q);
    if (auto *tr = dyn_cast<TruncInst>(I)) {
      auto *L = dyn_cast<LoadInst>(tr->getOperand(0));
      return tr->getSrcTy() == T &&
             (tr->hasNoUnsignedWrap() || (L && highBitsZero(*L, tr->getType()->getIntegerBitWidth()))) &&
             visit(tr->getOperand(0), q);
    }
    if (auto *z = dyn_cast<ZExtInst>(I))
      return z->getType() == T && visit(z->getOperand(0), q);
    if (auto *phi = dyn_cast<PHINode>(I)) {
      auto *pp = dyn_cast<PHINode>(q);
      if (pp && pp->getParent() != phi->getParent())
        pp = nullptr;
      for (unsigned i = 0; i < phi->getNumIncomingValues(); ++i) {
        const Value *qi = pp ? pp->getIncomingValueForBlock(phi->getIncomingBlock(i)) : q;
        if (!qi || !visit(phi->getIncomingValue(i), qi))
          return false;
      }
      return true;
    }
    Step st;
    st.def = I;
    if (isTheta(I)) {
      st.kind = Step::Theta;
      st.theta = cast<CallInst>(I);
      st.prev = st.theta->getArgOperand(0);
      steps.push_back({I, st});
      return visit(st.prev, q);
    }
    SmallVector<const Value *, 2> cand;
    if (isa<BinaryOperator>(I) || isa<UnaryOperator>(I) || isa<IntrinsicInst>(I))
      candidates(*I, cand);
    for (const Value *y : cand) {
      st.a = updateOf(*I, y);
      if (!st.a.op || !isa<Instruction>(y))
        continue;
      st.prev = y;
      size_t nm = cellOf.size(), ns = steps.size();
      steps.push_back({I, st});
      if (visit(y, q))
        return true;
      rollback(nm, ns);
    }
    return false;
  }

  void rollback(size_t nm, size_t ns) {
    while (cellOf.size() > nm) {
      start.erase(cellOf.back().first);
      cellOf.pop_back();
    }
    steps.resize(ns);
  }
};

bool matchCellChain(LoweringContext &ctx, StoreInst &S, Plan &p) {
  if (S.isVolatile() || hostAccess(ctx, S) || !spine::isQ(ctx, S.getValueOperand()))
    return false;
  Type *T = S.getValueOperand()->getType();
  if (!(T->isIntegerTy() || T->isFloatingPointTy()))
    return false;
  CellChain cc{ctx, S, T, {}, {}};
  if (!cc.visit(S.getValueOperand(), S.getPointerOperand()) || cc.steps.empty())
    return false;
  // cq-yv1ju (rule 2): a cq_theta of a quantum value a plain store copied into the cell rotates the value's own rail
  // (a classical value has none: its cell is the rail the rotation makes).
  for (auto &[def, st] : cc.steps)
    if (auto it = cc.start.find(dyn_cast<Instruction>(st.prev));
        st.theta && it != cc.start.end() && !p.ofStore.count(it->second) && !p.claimed.count(it->second) &&
        ctx.T.isQuantum(st.prev, ctx.S))
      return false;
  const uint64_t Sc = S.getDataLayout().getTypeStoreSize(T);
  auto stepOf = [&](const Instruction *I) -> const Step * {
    for (auto &s : cc.steps)
      if (s.first == I)
        return &s.second;
    return nullptr;
  };
  SmallPtrSet<const Value *, 16> chain;
  for (auto &m : cc.cellOf) {
    if (cc.start.count(m.first))
      continue;   // lowered by its own store's construction
    if (p.claimed.count(m.first))
      return false;
    chain.insert(m.first);
  }
  // A step under a branch on a chain value would be controlled by a copy of its own cell (in the same trip: a phi over a
  // back edge carries an earlier trip's value).
  DominatorTree &DT = spine::shared(ctx).dt(*S.getFunction());
  SmallPtrSet<const Value *, 16> seenCopy;
  std::function<bool(const Value *)> readsCopy = [&](const Value *v) {
    if (chain.count(v))
      return true;
    auto *I = dyn_cast<Instruction>(v);
    if (!I || !seenCopy.insert(I).second)
      return false;
    if (auto *phi = dyn_cast<PHINode>(I);
        phi && any_of(phi->blocks(), [&](const BasicBlock *b) { return DT.dominates(phi->getParent(), b); }))
      return false;
    return any_of(I->operands(), [&](const Use &u) { return readsCopy(u.get()); });
  };
  for (const BasicBlock &BB : *S.getFunction()) {
    const Instruction *t = BB.getTerminator();
    const Value *cond = nullptr;
    if (auto *br = dyn_cast<BranchInst>(t); br && br->isConditional())
      cond = br->getCondition();
    else if (auto *sw = dyn_cast<SwitchInst>(t))
      cond = sw->getCondition();
    if (!cond || !readsCopy(cond))
      continue;
    if (isa<SwitchInst>(t))
      return false;
    for (auto &[def, st] : cc.steps)
      if (predReads(ctx.preds().block(def->getParent()), Pred::atom(cond)))
        return false;
  }
  // A change between a value and its reader: a step of the chain, or a change of a cell not distinct from the chain's.
  auto change = [&](const Instruction &I, const Value *q, const Value *x) {
    if (&I == &S)
      return S.getValueOperand() != x;   // the chain's own store stores nothing
    return any_of(cc.steps, [&](auto &s) { return s.first == &I; }) ||
           (versionChange(ctx, I) && !changesOnlyDistinct(I, q, Sc));
  };
  // A step is on the cell from its own position: a bus load of a cell not distinct from the chain's between it and the
  // step or store that reads it reads the cell's old value in C (ip_read_theta: `r = g[j]` between the cq_theta of g[i]
  // and its store). shortcut: only a load of the chain cell's own object; another object is taken as distinct, as before
  // (cell pair `same`: a readonly list pointer); upgrade when a program loads an aliasing other pointer there
  auto changeEarly = [&](const Instruction &I, const Value *q, const Value *x) {
    if (auto *L = dyn_cast<LoadInst>(&I); L && !cc.cellOf.count(L) && !hostAccess(ctx, *L) &&
                                           getUnderlyingObject(L->getPointerOperand()) == getUnderlyingObject(q))
      return L->isVolatile() || !distinctCells(L->getPointerOperand(), L->getDataLayout().getTypeStoreSize(L->getType()),
                                               q, Sc, L->getDataLayout());
    return change(I, q, x);
  };
  SmallVector<std::pair<const Instruction *, const Instruction *>, 2> loads;   // (first other reader, chain value)
  for (auto &[x, q] : cc.cellOf) {
    if (auto it = cc.start.find(x); it != cc.start.end()) {
      // The chain starts at the preceding store's value: the cell holds it from that store to each chain reader.
      const StoreInst *St = it->second;
      for (const Use &u : x->uses()) {
        auto *ui = cast<Instruction>(u.getUser());
        if (!chain.count(ui))
          continue;
        if (const Step *st = stepOf(ui); st && st->prev != x)
          return false;
        const Instruction *at = ui;
        if (auto *phi = dyn_cast<PHINode>(ui))
          at = phi->getIncomingBlock(u)->getTerminator();
        if (!DT.dominates(St, at) || cycleAvoiding(at->getParent(), St->getParent()))
          return false;
        SmallVector<const Instruction *, 4> between;
        scanBetween(*St, *at, [&](const Instruction &I) { return &I != ui && change(I, q, x); }, between);
        if (!between.empty())
          return false;
      }
      continue;
    }
    if (const Step *st = stepOf(x)) {
      // The step's address is there; its other operands do not read the chain (rule 6).
      if (auto *pq = dyn_cast<Instruction>(q); pq && !DT.dominates(pq, x))
        return false;
      const Value *other = st->theta ? st->theta->getArgOperand(1) : st->a.z;
      SmallPtrSet<const Value *, 16> seen;
      if (other && readsAny(other, chain, seen))
        return false;
    }
    const Instruction *first = nullptr;   // the first other reader: it dominates the others
    for (const Use &u : x->uses()) {
      auto *ui = dyn_cast<Instruction>(u.getUser());
      if (!ui)
        return false;
      if (ui != &S && !chain.count(ui)) {
        // Another reader reads a plain load of the cell, taken at the first such reader.
        if (isa<PHINode>(ui))
          return false;
        if (auto *pq = dyn_cast<Instruction>(q); pq && !DT.dominates(pq, ui))
          return false;
        if (!first || DT.dominates(ui, first))
          first = ui;
      }
      if (const Step *st = stepOf(ui); st && st->prev != x)
        return false;   // the chain is a step's other operand
      const Instruction *at = ui;
      if (auto *phi = dyn_cast<PHINode>(ui))
        at = phi->getIncomingBlock(u)->getTerminator();
      // The reader runs again only after x is made again: x is the cell only up to its reader.
      if (cycleAvoiding(at->getParent(), x->getParent()))
        return false;
      if (ui != &S && !chain.count(ui))
        continue;   // cq-xdp8z: it reads the load taken at the first other reader, the cell need hold x only up to there
      SmallVector<const Instruction *, 4> between;
      scanBetween(*x, *at, [&](const Instruction &I) {
        return &I != ui && (stepOf(x) ? changeEarly(I, q, x) : change(I, q, x));
      }, between);
      if (!between.empty())
        return false;
    }
    if (first) {
      for (const User *u : x->users())
        if (u != &S && u != first && !chain.count(u) && !DT.dominates(first, cast<Instruction>(u)))
          return false;
      SmallVector<const Instruction *, 4> between;
      scanBetween(*x, *first, [&](const Instruction &I) { return &I != first && change(I, q, x); }, between);
      if (!between.empty())
        return false;
      loads.push_back({first, x});
    }
    // Every path from x reaches a reader of x (a load leaves the cell as it was).
    if (isa<LoadInst>(x))
      continue;
    auto readsOn = [&](const BasicBlock *from, const BasicBlock *s) {
      return any_of(x->uses(), [&](const Use &u) {
        auto *ui = cast<Instruction>(u.getUser());
        if (auto *phi = dyn_cast<PHINode>(ui))
          return phi->getParent() == s && phi->getIncomingBlock(u) == from;
        return ui->getParent() == s;
      });
    };
    if (any_of(x->users(), [&](const User *u) {
          auto *ui = cast<Instruction>(u);
          return !isa<PHINode>(ui) && ui->getParent() == x->getParent() && cq::comesBefore(x, ui);
        }))
      continue;
    SmallPtrSet<const BasicBlock *, 16> seen;
    SmallVector<const BasicBlock *, 16> w{x->getParent()};
    while (!w.empty()) {
      const BasicBlock *b = w.pop_back_val();
      if (succ_empty(b))
        return false;
      for (const BasicBlock *s : successors(b)) {
        if (readsOn(b, s))
          continue;
        if (s == x->getParent())
          return false;
        if (seen.insert(s).second)
          w.push_back(s);
      }
    }
  }
  for (auto &[def, st] : cc.steps) {
    auto F = std::make_unique<Form>();
    F->S = &S;
    F->ptr = cc.cellOf.lookup(def);
    F->T = T;
    F->U = def->getType();
    F->y = st.prev;
    F->steps.push_back(st);
    F->ends.push_back(0);
    F->atStep = true;
    p.earlyAt[def] = {F.get(), 0};
    p.forms.push_back(std::move(F));
  }
  for (auto &m : cc.cellOf)
    if (!cc.start.count(m.first)) {
      p.claimed.insert(m.first);
      p.chainMembers.insert(m.first);
    }
  for (auto &[r, x] : loads)
    p.loadAt[r].push_back({x, cc.cellOf.lookup(x)});
  p.claimed.insert(&S);
  if (auto *pp = dyn_cast<PHINode>(S.getPointerOperand()); pp && pp->hasOneUse())
    p.claimed.insert(pp);   // the steps address each edge's pointer
  return true;
}

Plan &plan(LoweringContext &ctx) {
  Function *out = &ctx.out();
  auto &p = plans[out];
  if (p && (Value *)p->out == out && p->orig == ctx.S.F)
    return *p;
  p = std::make_unique<Plan>();
  p->out = out;
  p->orig = ctx.S.F;
  // cq-yv1ju (rule 2): a cq_theta of the value a plain store copied into the cell rotates that value's own rail, not
  // the cell's copy of it; only a preceding form's store leaves its value in the cell alone. A classical value has no
  // rail: the cell's copy is the one the rotation makes.
  auto rotatesCopy = [&](const Form &F) {
    return F.Prev && ctx.T.isQuantum(F.y, ctx.S) && F.steps.front().kind == Step::Theta && !p->ofStore.count(F.Prev) &&
           !p->claimed.count(F.Prev);
  };
  for (Instruction &I : instructions(*const_cast<Function *>(ctx.S.F)))
    if (auto *S = dyn_cast<StoreInst>(&I))
      if (auto F = matchStore(ctx, *S); F && !needsSwapInTooEarly(ctx, *F) && !rotatesCopy(*F)) {
        p->ofStore[S] = F.get();
        p->forms.push_back(std::move(F));
      } else {
        matchCellChain(ctx, *S, *p);
      }
  DominatorTree &DT = spine::shared(ctx).dt(*ctx.S.F);
  // The first step of the next form on the same pointer reads the previous y' through the cell.
  DenseMap<const StoreInst *, SmallVector<const Value *, 1>> nextFirst;
  for (auto &F : p->forms)
    if (F->Prev && p->ofStore.count(F->Prev))
      nextFirst[F->Prev].push_back(F->steps.front().def);

  for (auto &Fp : p->forms) {
    Form &F = *Fp;
    if (F.atStep)
      continue;   // matchCellChain placed it
    const unsigned n = F.steps.size();
    unsigned ft = n;
    for (unsigned i = 0; i < n; ++i)
      if (F.steps[i].kind == Step::Theta) {
        ft = i;
        break;
      }
    auto isNextFirst = [&](const User *x) {
      auto it = nextFirst.find(F.S);
      return it != nextFirst.end() && is_contained(it->second, cast<Value>(x));
    };
    // The uses of a chain value that are not the chain, S, or the next form's first step.
    auto others = [&](const Value *v, const User *next) {
      SmallVector<const Use *, 2> r;
      for (const Use &u : v->uses()) {
        const User *x = u.getUser();
        if (x == next || x == F.S || isNextFirst(x) || p->chainMembers.count(dyn_cast<Instruction>(x)))
          continue;   // a cell chain's value starting at this store reads the cell
        r.push_back(&u);
      }
      return r;
    };
    auto nextOf = [&](unsigned i) -> const User * {
      const Value *nx = i + 1 < n ? F.steps[i + 1].def : (F.zext ? static_cast<const Value *>(F.zext) : F.S);
      return cast<User>(nx);
    };
    // Choice steps read y through their arms too.
    auto readsThroughArm = [&](const User *x, unsigned i) {
      if (i + 1 >= n)
        return false;
      return is_contained(F.steps[i + 1].arms, dyn_cast<Instruction>(x));
    };
    auto rest = [&](const Value *v, unsigned i) {
      SmallVector<const Use *, 2> r;
      for (const Use *u : others(v, nextOf(i)))
        if (!readsThroughArm(u->getUser(), i))
          r.push_back(u);
      return r;
    };

    // Before the first cq_theta: another reader reads a plain load taken before the swap-out, the bijections
    // recomputed on that copy. The last value of a chain with no cq_theta read only after the store is rule 5's later
    // reader of y' instead.
    int normalUpTo = -1;   // steps[0..normalUpTo] lowered at their own position; -1 with lowerY: y only
    bool lowerY = false;
    if (F.L) {
      const User *firstReader = F.trunc ? cast<User>(F.trunc) : nullptr;
      for (const Use &u : F.L->uses()) {
        const User *x = u.getUser();
        if (x == firstReader || x == cast<User>(F.steps[0].def) ||
            is_contained(F.steps[0].arms, dyn_cast<Instruction>(x)))
          continue;
        lowerY = true;
      }
      if (F.trunc)
        for (const Use &u : F.trunc->uses()) {
          const User *x = u.getUser();
          if (x == cast<User>(F.steps[0].def) || is_contained(F.steps[0].arms, dyn_cast<Instruction>(x)))
            continue;
          lowerY = true;
        }
    }
    SmallVector<unsigned, 2> ends;
    for (unsigned i = 0; i < n; ++i) {
      SmallVector<const Use *, 2> r = rest(F.steps[i].def, i);
      if (i == n - 1 && F.zext)
        for (const Use &u : F.zext->uses())
          if (u.getUser() != F.S && !isNextFirst(u.getUser()) && !p->chainMembers.count(dyn_cast<Instruction>(u.getUser())))
            r.push_back(&u);
      if (r.empty())
        continue;
      if (i < ft) {
        bool before = any_of(r, [&](const Use *u) { return !afterStore(ctx, *F.S, *u); });
        if (i < n - 1 || before)
          normalUpTo = i;
        else
          ends.push_back(i);
      } else {
        ends.push_back(i);
      }
    }
    if (normalUpTo >= 0)
      lowerY = true;
    F.normalUpTo = normalUpTo;
    if (ends.empty() || ends.back() != n - 1)
      ends.push_back(n - 1);
    F.ends = ends;

    if (F.L && !lowerY) {
      p->claimed.insert(F.L);
      if (F.trunc)
        p->claimed.insert(F.trunc);
    }
    for (unsigned i = 0; i < n; ++i) {
      if (int(i) <= normalUpTo)
        continue;
      if (auto *def = dyn_cast<Instruction>(F.steps[i].def))
        p->claimed.insert(def);
      for (const Instruction *a : F.steps[i].arms)
        p->claimed.insert(a);
    }
    // The zext of a last step lowered at its own position is lowered at its own position, on the recomputed copy.
    if (F.zext && normalUpTo != int(n) - 1)
      p->claimed.insert(F.zext);

    // A part that ends before S with a reader before S is emitted at that step: needsSwapInTooEarly found no bus access
    // between. A step lowered at its own position has its value there; its form stays at S.
    for (unsigned k = 0; k < F.ends.size(); ++k) {
      unsigned e = F.ends[k];
      if (int(e) <= normalUpTo)
        continue;
      SmallVector<const Use *, 2> r = rest(F.steps[e].def, e);
      if (e + 1 == n && F.zext)
        for (const Use &u : F.zext->uses())
          if (u.getUser() != F.S && !p->chainMembers.count(dyn_cast<Instruction>(u.getUser())))
            r.push_back(&u);
      bool early = any_of(r, [&](const Use *u) { return !afterStore(ctx, *F.S, *u); });
      if (early)
        p->earlyAt[dyn_cast<Instruction>(F.steps[e].def)] = {&F, k};
    }

    // Readers: where the copy of y is taken.
    if (!F.changes.empty()) {
      const Instruction *first = nullptr;
      for (const Instruction *c : F.changes)
        if (!c->isTerminator() && DT.dominates(c, F.S) &&
            all_of(F.changes, [&](const Instruction *o) { return o == c || DT.dominates(c, o); }))
          first = c;
      // No change before the others on every path: right after the interval's start, the load or the preceding store.
      if (first)
        p->copyBefore[first].push_back(&F);
      else
        p->copyAfter[F.L ? static_cast<const Instruction *>(F.L) : F.Prev].push_back(&F);
    }
  }
  return *p;
}

// -------------------------------------------------------------------------------------------------------------------
// The raw gates: nothing here is recorded with Uncompute.

struct Raw {
  CallInst *fwd;
  abi::TemplateSpec spec;
  SmallVector<Value *, 3> args;
};

Raw rawTemplate(LoweringContext &ctx, const abi::TemplateSpec &spec, ArrayRef<Operand> ops) {
  FunctionCallee fc = abi::declare(ctx.M, spec, /*unc=*/false);
  FunctionType *ft = fc.getFunctionType();
  if (ft->getNumParams() != ops.size())
    internalError("bus: " + abi::name(spec, false) + " takes another number of arguments");
  SmallVector<Value *, 3> args;
  for (unsigned i = 0; i < ops.size(); ++i) {
    Value *v = ops[i].handle ? ops[i].v : spine::codeAddressAsInt(ctx.B(), ops[i].v, ft->getParamType(i));
    if (v->getType() != ft->getParamType(i))
      internalError("bus: " + abi::name(spec, false) + " argument of the wrong type", v);
    args.push_back(v);
  }
  return Raw{ctx.B().CreateCall(fc, args), spec, args};
}

void rawUnc(LoweringContext &ctx, const Raw &r) {
  SmallVector<Value *, 4> args{r.fwd};
  args.append(r.args.begin(), r.args.end());
  ctx.B().CreateCall(abi::declare(ctx.M, r.spec, /*unc=*/true), args);
}

void freeRail(LoweringContext &ctx, Value *h) { ctx.emitCore(abi::CoreSpec{abi::Core::Free}, {h}); }

Operand zOperand(LoweringContext &ctx, const Value *z, Type *U) {
  // At a narrower width than z's own (xor_i1 of two _Bool cells): the view's rail, a zext's source, the literal.
  if (z->getType() != U) {
    spine::Shared &sh = spine::shared(ctx);
    if (auto *c = dyn_cast<ConstantInt>(z))
      return Operand{ConstantInt::get(U, c->getValue().trunc(U->getIntegerBitWidth())), false};
    if (auto it = sh.views.find(z); it != sh.views.end())
      return Operand{it->second.rail, true};
    if (auto *zx = dyn_cast<ZExtInst>(z); zx && zx->getSrcTy() == U)
      return ctx.operand(zx->getOperand(0));
    // A wide rail (a _Bool cell's load read at i8 for its other readers, cq-8dhs6): its low bits, a trunc template made
    // once and kept as z's view at U for every narrow reader.
    Operand o = ctx.operand(z);
    if (o.handle && z->getType()->isIntegerTy() && U->isIntegerTy() &&
        z->getType()->getIntegerBitWidth() > U->getIntegerBitWidth()) {
      abi::TemplateSpec s;
      s.op = "trunc";
      s.w = railTypeOf(z->getType());
      s.to = railTypeOf(U);
      Value *t = ctx.emitTemplate(s, {o});
      sh.views[z] = spine::Shared::View{t, U->getIntegerBitWidth()};
      return Operand{t, true};
    }
    return o;
  }
  return ctx.operand(z);
}

abi::TemplateSpec spec2(const char *op, RailType w, const char *shape) {
  abi::TemplateSpec s;
  s.op = op;
  s.w = w;
  s.shape = shape;
  return s;
}

// y' = u(y, z), or y = u^-1(y', z) with inverse set. Templates are appended to log.
Value *applyUpdate(LoweringContext &ctx, const Update &u, Value *y, Type *U, bool inverse, SmallVectorImpl<Raw> &log,
                   bool recorded = false) {
  if (!u.op)
    return y;
  RailType w = railTypeOf(U);
  StringRef op = u.op;
  auto emit = [&](const abi::TemplateSpec &s, ArrayRef<Operand> ops) -> Value * {
    if (recorded)
      return ctx.emitTemplate(s, ops);
    log.push_back(rawTemplate(ctx, s, ops));
    return log.back().fwd;
  };
  Operand Y{y, true};
  if (op == "fneg" || op == "bswap" || op == "bitreverse")
    return emit(spec2(u.op, w, ""), {Y});
  if (op == "fshl" || op == "fshr") {
    const char *o = (op == "fshl") != inverse ? "fshl" : "fshr";
    Operand s = ctx.operand(u.z);
    return emit(spec2(o, w, s.handle ? "" : "qql"), {Y, Y, s});
  }
  if (op == "mul") {
    APInt k = cast<ConstantInt>(u.z)->getValue();
    if (inverse)
      k = k.multiplicativeInverse();
    return emit(spec2("mul", w, "hl"), {Y, Operand{ConstantInt::get(U, k), false}});
  }
  Operand z = zOperand(ctx, u.z, U);
  const char *hlShape = z.handle ? "" : "hl";
  if (op == "add")
    return emit(spec2(inverse ? "sub" : "add", w, hlShape), {Y, z});
  if (op == "xor")
    return emit(spec2("xor", w, hlShape), {Y, z});
  // sub
  if (u.yFirst)
    return emit(spec2(inverse ? "add" : "sub", w, hlShape), {Y, z});
  return emit(spec2("sub", w, z.handle ? "" : "lh"), {z, Y});
}

Value *selectRaw(LoweringContext &ctx, Value *c, Value *a, Value *b, Type *U, SmallVectorImpl<Raw> &log) {
  log.push_back(rawTemplate(ctx, spec2("select", railTypeOf(U), ""), {Operand{c, true}, Operand{a, true}, Operand{b, true}}));
  return log.back().fwd;
}

// Rule 5 (under a quantum predicate) and rule 6: the update with the clean of the previous rail; returns the new rail.
// 212: forward templates, the composite under c, its garbage undone (it reads the old rail), then the inverse, the copy,
// the inverse undone, the old rail freed.
Value *updateAndClean(LoweringContext &ctx, const Step &st, Value *cur, Type *U, Value *c) {
  RailType w = railTypeOf(U);
  // CR rule 6, in-place update (cq-2h7xa): with no quantum predicate (under one the update is the composite select), a
  // plain add or xor of the swapped-out rail and a literal or another rail is one core gate on that rail.
  if (!c && st.kind == Step::Single && st.a.op && st.a.z && (StringRef(st.a.op) == "add" || StringRef(st.a.op) == "xor")) {
    Operand z = zOperand(ctx, st.a.z, U);
    if (!z.handle || z.v != cur) {
      bool add = StringRef(st.a.op) == "add";
      abi::CoreSpec gs{add ? (z.handle ? abi::Core::Add : abi::Core::Addc) : (z.handle ? abi::Core::Copy : abi::Core::Xorc), w};
      if (z.handle)
        ctx.emitCore(gs, {z.v, cur});
      else
        ctx.emitCore(gs, {cur, z.v});
      return cur;
    }
  }
  // A classical select condition is a seed for the composite (rule 7).
  Value *k = nullptr, *seed = nullptr;
  if (st.kind == Step::Choice) {
    Operand co = ctx.operand(st.cond);
    k = co.v;
    if (!co.handle) {
      seed = ctx.emitCore(abi::CoreSpec{abi::Core::Alloc, RailType{Kind::Int, 1}}, {co.v});
      k = seed;
    }
  }
  SmallVector<Raw, 4> F, I;
  Value *y1;
  if (st.kind == Step::Choice) {
    Value *a = applyUpdate(ctx, st.a, cur, U, false, F), *b = applyUpdate(ctx, st.b, cur, U, false, F);
    y1 = selectRaw(ctx, k, a, b, U, F);
  } else {
    y1 = applyUpdate(ctx, st.a, cur, U, false, F);
  }
  Value *yp = c ? selectRaw(ctx, c, y1, cur, U, F) : y1;
  for (unsigned i = F.size() - 1; i-- > 0;) {
    rawUnc(ctx, F[i]);
    freeRail(ctx, F[i].fwd);
  }
  Value *t0;
  if (st.kind == Step::Choice) {
    Value *a = applyUpdate(ctx, st.a, yp, U, true, I), *b = applyUpdate(ctx, st.b, yp, U, true, I);
    t0 = selectRaw(ctx, k, a, b, U, I);
  } else {
    t0 = applyUpdate(ctx, st.a, yp, U, true, I);
  }
  Value *t = c ? selectRaw(ctx, c, t0, yp, U, I) : t0;
  ctx.emitCore(abi::CoreSpec{abi::Core::Copy, w}, {t, cur});
  for (unsigned i = I.size(); i-- > 0;) {
    rawUnc(ctx, I[i]);
    freeRail(ctx, I[i].fwd);
  }
  freeRail(ctx, cur);
  if (seed)
    freeRail(ctx, seed);
  return yp;
}

void rotate(LoweringContext &ctx, const CallInst &T, Value *h, Type *U, Value *c) {
  Operand angle = ctx.operand(T.getArgOperand(1));
  abi::CoreSpec spec{angle.handle ? abi::Core::RyQAngle : abi::Core::Ry, railTypeOf(U), /*ctl=*/c != nullptr};
  SmallVector<Value *, 3> args;
  if (c)
    args.push_back(c);
  args.append({h, angle.v});
  ctx.emitCore(spec, args);
}

// Rule 5 (owner 2026-11-29, cq-eo3vg): at a classical address the swaps take no control. The cell is one fixed cell and
// every step between them is the identity on h where c is 0, so swap; steps; swap is the steps on the cell under c.
CallInst *swapCell(LoweringContext &ctx, Type *U, Operand addr, Value *h, Value *c) {
  if (!addr.handle)
    c = nullptr;
  abi::CoreSpec spec{abi::Core::QramSwap, railTypeOf(U), /*ctl=*/c != nullptr, /*hl=*/!addr.handle};
  SmallVector<Value *, 4> args;
  if (c)
    args.push_back(c);
  args.append({mem(ctx), addr.v, h});
  return ctx.emitCore(spec, args);
}

// One form: steps [from, to) on the cell.
void emitSteps(LoweringContext &ctx, const Form &F, unsigned from, unsigned to, Operand addr, Value *c) {
  LLVMContext &C = ctx.M.getContext();
  // Rules 5, 20 (owner 2026-11-30, cq-iyl1a): at a classical address, when every step is its gate on the register (a
  // rotation, or rule 6's in-place core gate: no predicate, add/xor), the steps act on the cell handle: no rail, no swap.
  bool cell = !addr.handle && all_of(ArrayRef<Step>(F.steps).slice(from, to - from), [&](const Step &st) {
    return st.kind == Step::Theta || (!c && st.kind == Step::Single && st.a.op && st.a.z &&
                                      (StringRef(st.a.op) == "add" || StringRef(st.a.op) == "xor"));
  });
  CallInst *h = cell ? ctx.emitCore(abi::CoreSpec{abi::Core::Cell, railTypeOf(F.U)}, {mem(ctx), addr.v})
                     : ctx.emitCore(abi::CoreSpec{abi::Core::Alloc, railTypeOf(F.U)},
                                    {Constant::getNullValue(irTypeOf(C, railTypeOf(F.U)))});
  ctx.unc().noteVersionChange(h);
  if (!cell)
    swapCell(ctx, F.U, addr, h, c);
  Value *cur = h;
  for (unsigned i = from; i < to; ++i) {
    const Step &st = F.steps[i];
    if (st.kind == Step::Theta)
      rotate(ctx, *st.theta, cur, F.U, c);
    else
      cur = updateAndClean(ctx, st, cur, F.U, c);
  }
  // Rule 20 Data: the rail swapped back (an atomic add/sub/xor's too), at a classical address too (cq-q4ykp).
  // shortcut: the cell form has no rail to announce (BACKEND_ABI §1.10 takes no cell handle there); announce the cell
  // handle once the ABI and the backend take one.
  if (!cell && (!F.S || storesData(F.S->getValueOperand())))
    announceData(ctx, cur);
  Instruction *in = cell ? &*std::prev(ctx.B().GetInsertPoint()) : swapCell(ctx, F.U, addr, cur, c);
  // Rule 5: the steps' other operands are undone after the second swap, a bus load copy too (`*p += *q`: its un-copy at
  // an address rail may read this cell, 191; between the swaps the cell holds |0>).
  auto read = [&](Operand o) {
    if (o.handle)
      ctx.unc().noteUse(ctx.unc().idOf(o.v), in);
  };
  // The control is read up to the second swap, uncontrolled at a classical address too: no bus access (a load copy's
  // _unc that the control reads, say of this same cell) lies between the swaps.
  if (c && ctx.unc().recorded(c))
    read(Operand{c, true});
  auto readUpdate = [&](const Update &u) {
    if (u.op && u.z)
      read(zOperand(ctx, u.z, F.U));
  };
  for (unsigned i = from; i < to; ++i) {
    const Step &st = F.steps[i];
    if (st.kind == Step::Theta) {
      read(ctx.operand(st.theta->getArgOperand(1)));
      continue;
    }
    readUpdate(st.a);
    if (st.kind == Step::Choice) {
      readUpdate(st.b);
      read(ctx.operand(st.cond));
    }
  }
  if (!cell)
    freeRail(ctx, cur);
}

// Does a value of the chain have a reader the next form's step, or S, does not account for?
bool hasReader(const Form &F, const Value *v, const Plan &P) {
  for (const User *u : v->users()) {
    if (u == F.S || u == F.zext)
      continue;
    if (auto *I = dyn_cast<Instruction>(u)) {
      if (P.chainMembers.count(I))
        continue;
      bool chain = any_of(F.steps, [&](const Step &st) { return st.def == I || is_contained(st.arms, I); });
      if (chain)
        continue;
      bool next = any_of(P.forms, [&](const std::unique_ptr<Form> &o) {
        return o->Prev && o->Prev == F.S && o->normalUpTo < 0 && o->steps.front().def == I;
      });
      if (next)
        continue;
    }
    return true;
  }
  return false;
}

// The plain load after the swap-in that a later reader reads (rule 5, Readers: at the form's width), bound. A reader of
// the zext that reads it at the form's width (a compare at i1, a form's step) reads that one load too.
void bindReaders(LoweringContext &ctx, const Form &F, const Plan &P, unsigned e, Operand addr) {
  if (int(e) <= F.normalUpTo)
    return;   // lowered at its own position: its readers read that rail
  const Value *v = F.steps[e].def;
  bool narrow = hasReader(F, v, P), wide = false;
  if (e + 1 == F.steps.size() && F.zext)
    for (const Use &u : F.zext->uses()) {
      const User *x = u.getUser();
      if (x == F.S || P.chainMembers.count(dyn_cast<Instruction>(x)))
        continue;
      bool step = false, next = false;
      for (const std::unique_ptr<Form> &o : P.forms) {
        step |= any_of(o->steps, [&](const Step &st) { return st.def == x && st.a.z == F.zext; });
        next |= o->Prev == F.S && o->normalUpTo < 0 && o->steps.front().def == x;
      }
      if (next)
        continue;
      if (step || spine::narrowUse(ctx, u, F.U->getIntegerBitWidth())) {
        narrow = true;
        if (!step)
          spine::shared(ctx).narrowSkipped.insert(F.zext);
      } else {
        wide = true;
      }
    }
  if (narrow)
    spine::bindOperand(ctx, v, Operand{emitLoad(ctx, F.U, addr), true});
  if (wide)
    spine::bindOperand(ctx, F.zext, Operand{emitLoad(ctx, F.T, addr), true});
}

void emitPart(LoweringContext &ctx, Form &F, const Plan &P, unsigned k) {
  unsigned e = F.ends[k];
  if (F.emitted > e)
    return;
  Operand addr = address(ctx, F.ptr);
  Value *c = accessControl(ctx);
  emitSteps(ctx, F, F.emitted, e + 1, addr, c);
  F.emitted = e + 1;
  if (!F.atStep)   // its readers are the chain's, claimed
    bindReaders(ctx, F, P, e, addr);
}

// -------------------------------------------------------------------------------------------------------------------
// Readers: the test d, the copy, the second branch.

Value *cellsDisjoint(IRBuilder<> &B, Value *p, uint64_t Sp, Value *q, uint64_t Sq) {
  Type *I64 = p->getType();
  Value *a = B.CreateICmpUGE(B.CreateSub(q, p), ConstantInt::get(I64, Sp));
  Value *b = B.CreateICmpUGE(B.CreateSub(p, q), ConstantInt::get(I64, Sq));
  return B.CreateAnd(a, b);
}

// Readers: a value live at `at`, one the walker has already bound.
bool liveAt(LoweringContext &ctx, const Value *v, const Instruction &at) {
  if (!ctx.bound(v))
    return false;
  auto *I = dyn_cast<Instruction>(v);
  return !I || spine::shared(ctx).dt(*at.getFunction()).dominates(I, &at);
}

bool chainInstruction(const Instruction &I) {
  if (I.getType()->isVectorTy())
    return false;
  if (isa<GetElementPtrInst>(I))
    return true;
  switch (I.getOpcode()) {
  case Instruction::BitCast:
  case Instruction::AddrSpaceCast:
  case Instruction::PtrToInt:
  case Instruction::IntToPtr:
  case Instruction::Trunc:
  case Instruction::ZExt:
  case Instruction::SExt:
    return true;
  default:
    return false;
  }
}

// Rule 5, Readers: a classical address is computable at `at` when it is a getelementptr/cast chain over classical values
// live there, wherever the IR places the chain.
bool computableAt(LoweringContext &ctx, const Value *v, const Instruction &at) {
  if (liveAt(ctx, v, at)) {
    Operand o = ctx.operand(v);
    return !o.handle && o.v->getType() == v->getType();
  }
  auto *I = dyn_cast<Instruction>(v);
  return I && chainInstruction(*I) &&
         all_of(I->operands(), [&](const Use &u) { return computableAt(ctx, u.get(), at); });
}

// The chain computed here. It runs ahead of its place, also on a path the program's own chain never reaches: no poison
// flags (d is branched on).
Value *chainValue(LoweringContext &ctx, const Value *v, const Instruction &at, DenseMap<const Value *, Value *> &done) {
  if (liveAt(ctx, v, at))
    return ctx.operand(v).v;
  if (Value *c = done.lookup(v))
    return c;
  Instruction *c = cast<Instruction>(v)->clone();
  c->dropPoisonGeneratingFlags();
  for (unsigned i = 0; i < c->getNumOperands(); ++i)
    c->setOperand(i, chainValue(ctx, cast<Instruction>(v)->getOperand(i), at, done));
  ctx.B().Insert(c);
  done[v] = c;
  return c;
}

// A change the test d can see: a bus store or in-place form at an address computable at `at`.
bool testable(LoweringContext &ctx, const Instruction &ch, const Instruction &at) {
  auto *St = dyn_cast<StoreInst>(&ch);
  return St && !St->isVolatile() && !hostAccess(ctx, *St) && computableAt(ctx, St->getPointerOperand(), at);
}

// The run-time address of such a change and the cells it touches.
std::pair<Value *, uint64_t> changeCells(LoweringContext &ctx, const Instruction &ch, const Instruction &at,
                                         DenseMap<const Value *, Value *> &done) {
  auto *St = cast<StoreInst>(&ch);
  const Value *q = St->getPointerOperand();
  Value *a = liveAt(ctx, q, at)
                 ? address(ctx, q).v
                 : ctx.B().CreatePtrToInt(chainValue(ctx, q, at, done), Type::getInt64Ty(ctx.M.getContext()));
  const DataLayout &DL = ctx.M.getDataLayout();
  return {a, uint64_t(DL.getTypeStoreSize(St->getValueOperand()->getType()))};
}

void takeCopy(LoweringContext &ctx, Form &F, const Instruction &at) {
  IRBuilder<> &B = ctx.B();
  const DataLayout &DL = ctx.M.getDataLayout();
  F.d = nullptr;
  F.copied = true;
  Operand addr = address(ctx, F.ptr);
  Value *d = nullptr;
  if (!addr.handle) {
    uint64_t Sp = DL.getTypeStoreSize(F.U);
    if (all_of(F.changes, [&](const Instruction *ch) { return testable(ctx, *ch, at); })) {
      DenseMap<const Value *, Value *> done;
      SmallVector<std::pair<Value *, uint64_t>, 2> cells;
      for (const Instruction *ch : F.changes)
        cells.push_back(changeCells(ctx, *ch, at, done));
      for (auto &[q, Sq] : cells) {
        Value *t = cellsDisjoint(B, addr.v, Sp, q, Sq);
        d = d ? B.CreateAnd(d, t) : t;
      }
    }
  }
  F.copyAddr = addr;
  F.copyCtl = accessControl(ctx);
  if (!d) {
    F.copy = emitLoad(ctx, F.U, addr);
    return;
  }
  // `br d` around the plain load; its handle reaches the second branch through a classical phi, poison where d = 1.
  LLVMContext &C = ctx.M.getContext();
  Function &out = ctx.out();
  BasicBlock *from = B.GetInsertBlock();
  BasicBlock *over = BasicBlock::Create(C, "", &out);
  BasicBlock *join = BasicBlock::Create(C, "", &out);
  B.CreateCondBr(d, join, over);
  B.SetInsertPoint(over);
  Value *m = mem(ctx);
  Value *ctl = F.copyCtl;
  abi::CoreSpec spec{abi::Core::QramLoad, railTypeOf(F.U), /*ctl=*/ctl != nullptr, /*hl=*/true};
  SmallVector<Value *, 3> args;
  if (ctl)
    args.push_back(ctl);
  args.append({m, addr.v});
  CallInst *load = ctx.emitCore(spec, args);
  B.CreateBr(join);
  B.SetInsertPoint(join);
  PHINode *phi = B.CreatePHI(load->getType(), 2);
  phi->addIncoming(PoisonValue::get(load->getType()), from);
  phi->addIncoming(load, over);
  F.d = d;
  F.copy = phi;
}

// The steps act on the copy (rule 2) and the store is a kept store. rails: the rail of each step's value.
void stepsOnCopy(LoweringContext &ctx, Form &F, Value *copy, bool phiCopy, SmallVectorImpl<Value *> &rails) {
  Value *c = accessControl(ctx);
  Value *cur = copy;
  RailId cid = phiCopy ? ctx.unc().recordExternal(copy, Role::Overtaken) : ctx.unc().idOf(copy);
  bool rotated = false;
  for (const Step &st : F.steps) {
    if (st.kind == Step::Theta) {
      rotate(ctx, *st.theta, cur, F.U, c);
      CallInst *gate = cast<CallInst>(&*std::prev(ctx.B().GetInsertPoint()));
      if (cur == copy) {
        rotated = true;
        if (phiCopy)
          ctx.unc().setRole(cid, Role::Frozen);
        else
          ctx.unc().freezeLoadCopy(cid);
      } else {
        ctx.unc().setRole(ctx.unc().idOf(cur), Role::Frozen);
      }
      ctx.unc().noteNonDiagonal(ctx.unc().idOf(cur), gate);
    } else if (st.kind == Step::Single) {
      SmallVector<Raw, 1> none;
      cur = applyUpdate(ctx, st.a, cur, F.U, false, none, /*recorded=*/true);
    } else {
      // A select over the arms' rails (rule 9): a template on a rail condition, a classical select over the handles.
      SmallVector<Raw, 1> none;
      Value *a = applyUpdate(ctx, st.a, cur, F.U, false, none, true), *b = applyUpdate(ctx, st.b, cur, F.U, false, none, true);
      Operand k = ctx.operand(st.cond);
      if (k.handle) {
        cur = ctx.emitTemplate(spec2("select", railTypeOf(F.U), ""), {k, Operand{a, true}, Operand{b, true}});
      } else {
        auto *m = cast<Instruction>(ctx.B().CreateSelect(k.v, a, b));
        ctx.unc().recordMerge(m);
        cur = m;
      }
    }
    rails.push_back(cur);
  }
  emitKeptStore(ctx, F.U, F.copyAddr, Operand{cur, true}, storesData(F.S->getValueOperand()));
  if (phiCopy && !rotated && cur != copy) {
    // A copy nothing rotated is un-copied after its reader and, overtaken, not freed (rule 5 sentence 1).
    SmallVector<Value *, 4> args{copy};
    if (F.copyCtl)
      args.push_back(F.copyCtl);
    args.append({mem(ctx), F.copyAddr.v});
    abi::CoreSpec spec{abi::Core::QramLoad, railTypeOf(F.U), F.copyCtl != nullptr, !F.copyAddr.handle, /*unc=*/true};
    ctx.emitCore(spec, args);
  }
}

void lowerWithChanges(LoweringContext &ctx, Form &F, const Plan &P) {
  if (!F.copied || !F.copy) {
    // The interval's first change was not walked before the store: the copy is taken here.
    F.copyAddr = address(ctx, F.ptr);
    F.copyCtl = accessControl(ctx);
    F.copy = emitLoad(ctx, F.U, F.copyAddr);
    F.d = nullptr;
  }
  F.copied = false;
  IRBuilder<> &B = ctx.B();
  SmallVector<Value *, 4> rails;
  // The zext of the last step read outside the chain: the last step's value is bound and the zext is made from it where
  // read (LoweringContext::operand's narrowSkipped zext), as bindReaders binds it on the path without changes.
  const unsigned last = F.steps.size() - 1;
  bool zextRead = F.zext && int(last) > F.normalUpTo && any_of(F.zext->users(), [&](const User *x) {
                    return x != F.S && !P.chainMembers.count(dyn_cast<Instruction>(x));
                  });
  if (zextRead)
    spine::shared(ctx).narrowSkipped.insert(F.zext);
  auto bound = [&](unsigned e) {
    return int(e) > F.normalUpTo && (hasReader(F, F.steps[e].def, P) || (e == last && zextRead));
  };
  if (!F.d) {
    stepsOnCopy(ctx, F, F.copy, /*phiCopy=*/false, rails);
    for (unsigned e : F.ends)
      if (bound(e))
        spine::bindOperand(ctx, F.steps[e].def, Operand{rails[e], true});
    return;
  }
  LLVMContext &C = ctx.M.getContext();
  Function &out = ctx.out();
  BasicBlock *form = BasicBlock::Create(C, "", &out);
  BasicBlock *over = BasicBlock::Create(C, "", &out);
  BasicBlock *join = BasicBlock::Create(C, "", &out);
  BranchInst *br1 = B.CreateCondBr(F.d, form, over);
  // Rule 5 sentence 1: a load copy of y (the form's load, or the plain load a reader of a forwarded y reads) whose
  // readers all run before the store is un-copied before the form changes the cell, and freed; at the join it would be
  // overtaken, garbage inside a cq_invert region (cq-8dhs6).
  SmallVector<RailId, 2> early;
  for (const Value *v : {F.y, static_cast<const Value *>(F.L)}) {
    if (!v || isa<Constant>(v) || !ctx.bound(v))
      continue;
    // Every reader, and every value computed from it (its rail reads the copy: un-copying it uncomputes them first),
    // runs before the store.
    SmallPtrSet<const Value *, 16> seen;
    std::function<bool(const Value *)> before = [&](const Value *x) {
      return all_of(x->users(), [&](const User *u) {
        auto *I = dyn_cast<Instruction>(u);
        if (!I)
          return false;
        if (I == F.S || I == F.trunc || I == F.zext ||
            any_of(F.steps, [&](const Step &st) { return st.def == I || is_contained(st.arms, I); }))
          return true;
        return !reachesReader(F.S, I, v) && (!seen.insert(I).second || before(I));
      });
    };
    if (!before(v))
      continue;
    Operand o = ctx.operand(v);
    auto *lc = o.handle ? dyn_cast<CallInst>(o.v) : nullptr;
    if (!lc || !lc->getCalledFunction() || !lc->getCalledFunction()->getName().starts_with("cqrt_qram_load_"))
      continue;
    RailId id = ctx.unc().idOf(lc);
    if (ctx.unc().liveRole(id) && !is_contained(early, id))
      early.push_back(id);
  }
  if (!early.empty())
    ctx.unc().resolveAt(br1, early);
  B.SetInsertPoint(form);
  Operand addr = address(ctx, F.ptr);
  Value *fc = accessControl(ctx);
  // Each part on the cell, the plain load of a value with a reader after its swap-in.
  SmallVector<std::pair<unsigned, Value *>, 2> loaded;
  unsigned from = 0;
  for (unsigned e : F.ends) {
    emitSteps(ctx, F, from, e + 1, addr, fc);
    from = e + 1;
    if (bound(e))
      loaded.push_back({e, emitLoad(ctx, F.U, addr)});
  }
  BasicBlock *formEnd = B.GetInsertBlock();
  B.CreateBr(join);
  B.SetInsertPoint(over);
  stepsOnCopy(ctx, F, F.copy, /*phiCopy=*/true, rails);
  BasicBlock *overEnd = B.GetInsertBlock();
  BranchInst *br2 = B.CreateBr(join);
  ctx.unc().flushBefore(br2);
  B.SetInsertPoint(join);
  for (auto &[e, l] : loaded) {
    PHINode *phi = B.CreatePHI(l->getType(), 2);
    phi->addIncoming(l, formEnd);
    phi->addIncoming(rails[e], overEnd);
    ctx.unc().recordMerge(phi);
    spine::bindOperand(ctx, F.steps[e].def, Operand{phi, true});
  }
  // Rule 5 sentence 1: a load copy only the steps read (an angle, an operand) is un-copied here, past the two arms that
  // read it, not left to a later flush: the arms are one trip of a classical loop like any other code.
  SmallVector<RailId, 2> done;
  DominatorTree &DT = spine::shared(ctx).dt(*F.S->getFunction());
  auto consider = [&](const Value *orig) {
    if (!orig || isa<Constant>(orig) || !ctx.bound(orig))
      return;
    if (!all_of(orig->users(), [&](const User *u) {
          auto *I = dyn_cast<Instruction>(u);
          return I && (DT.dominates(I, F.S) || any_of(F.steps, [&](const Step &st) { return st.def == I; }));
        }))
      return;
    Operand o = ctx.operand(orig);
    auto *lc = o.handle ? dyn_cast<CallInst>(o.v) : nullptr;
    if (!lc || !lc->getCalledFunction() || !lc->getCalledFunction()->getName().starts_with("cqrt_qram_load_"))
      return;
    for (const User *u : lc->users()) {
      auto *g = dyn_cast<CallInst>(u);
      const Function *G = g ? g->getCalledFunction() : nullptr;
      if (!G || !(g->getParent() == form || g->getParent() == over) ||
          !(G->getName().starts_with("cqrt_") || G->getName().starts_with("cq_template_")))
        return;
    }
    if (ctx.unc().liveRole(ctx.unc().idOf(lc)))
      done.push_back(ctx.unc().idOf(lc));
  };
  for (const Step &st : F.steps) {
    if (st.theta)
      consider(st.theta->getArgOperand(1));
    consider(st.a.z);
  }
  if (!done.empty()) {
    Instruction *at = cast<Instruction>(B.CreateFreeze(PoisonValue::get(B.getInt1Ty())));
    ctx.unc().resolveAt(at, done);
    at->eraseFromParent();
    B.SetInsertPoint(join);
  }
}

// x = a plain load of its cell q. Lowered again (rule 17: a region's value read after cq_invert_end is made again
// there), the new load replaces the binding.
void bindCellLoad(LoweringContext &ctx, const Instruction *x, const Value *q) {
  Operand o{emitLoad(ctx, x->getType(), address(ctx, q)), true};
  if (ctx.bound(x))
    ctx.rebind(x, {o});
  else
    spine::bindOperand(ctx, x, o);
}

} // namespace

// -------------------------------------------------------------------------------------------------------------------

bool reloadChainValue(LoweringContext &ctx, const Instruction &x, bool bind) {
  if (x.getFunction() != ctx.S.F)
    return false;
  Plan &P = plan(ctx);
  for (auto &[r, xs] : P.loadAt)
    for (auto &[y, q] : xs)
      if (y == &x) {
        if (bind)
          bindCellLoad(ctx, y, q);
        return true;
      }
  // cq-xdp8z: the last step of a form (or its zext), which its other readers read as a plain load of the cell taken at
  // the form's end (bindReaders), is that cell's value as a chain value is.
  for (auto &F : P.forms)
    if (F->changes.empty() && !F->atStep && F->normalUpTo + 1 < int(F->steps.size()) &&
        (F->steps.back().def == &x || F->zext == &x)) {
      if (bind)
        bindCellLoad(ctx, &x, F->ptr);
      return true;
    }
  return false;
}

bool inPlaceBefore(LoweringContext &ctx, Instruction &I) {
  if (I.getFunction() != ctx.S.F)
    return false;
  Plan &P = plan(ctx);
  if (auto it = P.loadAt.find(&I); it != P.loadAt.end())
    for (auto &[x, q] : it->second)   // rule 5 Same cell: another reader of a chain value
      bindCellLoad(ctx, x, q);
  if (auto it = P.copyBefore.find(&I); it != P.copyBefore.end())
    for (Form *F : it->second)
      takeCopy(ctx, *F, I);
  if (auto it = P.earlyAt.find(&I); it != P.earlyAt.end()) {
    Form &F = *it->second.first;
    for (unsigned k = 0; k <= it->second.second; ++k)
      emitPart(ctx, F, P, k);
    if (F.atStep)
      F.emitted = 0;   // a loop body lowered again
    return true;
  }
  return P.claimed.count(&I) != 0;
}

void inPlaceAfter(LoweringContext &ctx, Instruction &I) {
  if (I.getFunction() != ctx.S.F)
    return;
  Plan &P = plan(ctx);
  if (auto it = P.copyAfter.find(&I); it != P.copyAfter.end())
    for (Form *F : it->second)
      takeCopy(ctx, *F, I);
}

bool inPlaceOnCell(LoweringContext &ctx, const Instruction &I) {
  if (I.getFunction() != ctx.S.F)
    return false;
  return plan(ctx).claimed.count(&I) != 0;
}

bool isInPlaceForm(LoweringContext &ctx, const StoreInst &S) {
  if (S.getFunction() != ctx.S.F)
    return false;
  return plan(ctx).ofStore.count(&S) != 0;
}

void lowerInPlace(LoweringContext &ctx, StoreInst &S) {
  Plan &P = plan(ctx);
  Form &F = *P.ofStore.lookup(&S);
  if (!F.changes.empty())
    return lowerWithChanges(ctx, F, P);
  for (unsigned k = 0; k < F.ends.size(); ++k)
    emitPart(ctx, F, P, k);
  F.emitted = 0;   // a loop body lowered again
}

// Rule 4: an add, sub or xor is the in-place form, its result a plain load before the swap-out.
void lowerInPlaceRMW(LoweringContext &ctx, AtomicRMWInst &R) {
  Type *T = R.getValOperand()->getType();
  Operand addr = address(ctx, R.getPointerOperand());
  if (!R.use_empty())
    spine::bindOperand(ctx, &R, Operand{emitLoad(ctx, T, addr), true});
  Form F;
  F.U = F.T = T;
  Step st;
  st.def = &R;
  st.a.z = R.getValOperand();
  switch (R.getOperation()) {
  case AtomicRMWInst::Add: st.a.op = "add"; break;
  case AtomicRMWInst::Sub: st.a.op = "sub"; break;
  case AtomicRMWInst::Xor: st.a.op = "xor"; break;
  default: internalError("bus: lowerInPlaceRMW of another operation", &R);
  }
  F.steps.push_back(st);
  emitSteps(ctx, F, 0, 1, addr, accessControl(ctx));
}

// Rule 5 Width casts: a load of a _Bool cell used as i1 is one access at i1. Every reader is a trunc to i1 (nuw, or the
// range fact), or an equality compare with a value readable at i1.
bool isBoolCellLoad(LoweringContext &ctx, const LoadInst &L) {
  SmallPtrSet<const LoadInst *, 4> visiting;
  std::function<bool(const LoadInst &)> test = [&](const LoadInst &X) -> bool {
    if (!X.getType()->isIntegerTy(8) || X.isVolatile() || X.use_empty())
      return false;
    if (!visiting.insert(&X).second)
      return true;
    bool range = range01(X);
    for (const Use &U : X.uses()) {
      const User *u = U.getUser();
      if (auto *t = dyn_cast<TruncInst>(u)) {
        if (!t->getType()->isIntegerTy(1) || !(t->hasNoUnsignedWrap() || range))
          return false;
        continue;
      }
      auto *cmp = dyn_cast<ICmpInst>(u);
      if (!cmp || !cmp->isEquality() || !range)
        return false;
      const Value *o = cmp->getOperand(1 - U.getOperandNo());
      if (auto *c = dyn_cast<ConstantInt>(o)) {
        if (c->getValue().getActiveBits() > 1)
          return false;
        continue;
      }
      if (auto *ol = dyn_cast<LoadInst>(o)) {
        if (hostAccess(ctx, *ol) || !test(*ol))
          return false;
        continue;
      }
      if (!spine::narrowUse(ctx, U, 1))
        return false;
    }
    return true;
  };
  return !hostAccess(ctx, L) && test(L);
}

void lowerBoolCellLoad(LoweringContext &ctx, LoadInst &L) {
  Type *I1 = Type::getInt1Ty(ctx.M.getContext());
  CallInst *h = emitLoad(ctx, I1, address(ctx, L.getPointerOperand()));
  spine::shared(ctx).views[&L] = spine::Shared::View{h, 1, /*cell=*/true};
  spine::bindOperand(ctx, &L, Operand{h, true});
}

} // namespace cq::bus
