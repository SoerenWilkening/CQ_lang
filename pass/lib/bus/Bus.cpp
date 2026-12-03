// The one bus (CR rules 5, 20, 21; ABI §1.10): the handle, addresses, loads, kept stores, atomics.
#include "BusInternal.h"

#include "cq/Abi.h"
#include "cq/Order.h"
#include "cq/Aggregates.h"
#include "cq/Predicate.h"
#include "../spine/SpineInternal.h"
#include "llvm/IR/Constants.h"
#include "llvm/IR/DataLayout.h"
#include "llvm/IR/GetElementPtrTypeIterator.h"
#include "llvm/IR/Operator.h"

using namespace llvm;

namespace cq::bus {

namespace {

RailType accessType(LLVMContext &C, Type *T) {
  return railTypeOf(T->isPointerTy() ? Type::getInt64Ty(C) : T);
}

// A classical pointer's address, spelled as rule 20 says: the constant expression for a global, the ptrtoint
// instruction otherwise (one per block is enough; the position is not compared).
Value *classicalAddress(LoweringContext &ctx, Value *p) {
  Type *I64 = Type::getInt64Ty(ctx.M.getContext());
  if (!p->getType()->isPointerTy()) {
    if (!p->getType()->isIntegerTy(64))
      internalError("bus: a classical address that is neither a pointer nor an i64", p);
    return p;
  }
  if (auto *c = dyn_cast<Constant>(p))
    return ConstantExpr::getPtrToInt(c, I64);
  IRBuilder<> &B = ctx.B();
  BasicBlock *bb = B.GetInsertBlock();
  for (User *u : p->users())
    if (auto *pi = dyn_cast<PtrToIntInst>(u);
        pi && pi->getParent() == bb && pi->getType() == I64 &&
        (B.GetInsertPoint() == bb->end() || cq::comesBefore(pi, &*B.GetInsertPoint())))
      return pi;
  return B.CreatePtrToInt(p, I64);
}

Operand addressOf(LoweringContext &ctx, const Value *p);

bool classicalPointer(LoweringContext &ctx, const Value *p) { return ctx.bound(p) && !ctx.operand(p).handle; }

// Rule 20 address literals: the pointer before the deepest getelementptr without inbounds in G's classical chain (G
// included), nullptr when the chain is all inbounds (its literal is spelled as before).
const Value *literalRoot(LoweringContext &ctx, const GEPOperator &G) {
  const Value *P = G.getPointerOperand();
  if (!classicalPointer(ctx, P))
    return nullptr;
  const Value *lit = G.isInBounds() ? nullptr : P;
  for (auto *g = dyn_cast<GEPOperator>(P); g && classicalPointer(ctx, g->getPointerOperand());
       g = dyn_cast<GEPOperator>(g->getPointerOperand()))
    if (!g->isInBounds())
      lit = g->getPointerOperand();
  return lit;
}

// P - lit over P's classical getelementptr chain: a constant where every offset is one, else the classical difference.
Value *chainOffset(LoweringContext &ctx, const Value *P, const Value *lit) {
  const DataLayout &DL = ctx.M.getDataLayout();
  Type *I64 = Type::getInt64Ty(ctx.M.getContext());
  APInt acc(64, 0);
  for (const Value *v = P; v != lit; v = cast<GEPOperator>(v)->getPointerOperand()) {
    APInt o(64, 0);
    if (!cast<GEPOperator>(v)->accumulateConstantOffset(DL, o))
      return ctx.B().CreateSub(classicalAddress(ctx, ctx.operand(P).v), classicalAddress(ctx, ctx.operand(lit).v));
    acc += o;
  }
  return ConstantInt::get(I64, acc);
}

// Rule 20 Address arithmetic: the tainted indices brought to i64, scaled, added per getelementptr; everything
// untainted is one classical i64, the _hl literal. Address literals: where the chain has a getelementptr without
// inbounds, the literal is the pointer before it and every other classical part is added on the rail side. An inbounds
// step is in bounds only in index order (cq-3v6fh): the offsets after the first tainted index (the tail) go on the rail
// side too, before the literal.
Operand gepAddress(LoweringContext &ctx, const GEPOperator &G) {
  const DataLayout &DL = ctx.M.getDataLayout();
  LLVMContext &C = ctx.M.getContext();
  Type *I64 = Type::getInt64Ty(C);
  RailType w64{Kind::Int, 64};
  IRBuilder<> &B = ctx.B();
  const Value *lit = literalRoot(ctx, G);
  Operand base = lit ? Operand{nullptr, false} : addressOf(ctx, G.getPointerOperand());
  uint64_t constant = 0;
  Value *classical = base.handle ? nullptr : base.v;
  Value *rail = nullptr;
  bool split = !lit && !base.handle;   // with a literal root or a rail base every classical part is on the rail side
  uint64_t tailConstant = 0;
  Value *tail = nullptr;
  auto addRail = [&](Value *r) {
    if (!rail) {
      rail = r;
      return;
    }
    abi::TemplateSpec add;
    add.op = "add";
    add.w = w64;
    rail = ctx.emitTemplate(add, {Operand{rail, true}, Operand{r, true}});
  };
  auto addClassical = [&](Value *v) {
    Value *&acc = split && rail ? tail : classical;
    acc = acc ? B.CreateAdd(acc, v) : v;
  };
  for (gep_type_iterator I = gep_type_begin(G), E = gep_type_end(G); I != E; ++I) {
    const Value *idx = I.getOperand();
    uint64_t &k = split && rail ? tailConstant : constant;
    if (StructType *st = I.getStructTypeOrNull()) {
      k += DL.getStructLayout(st)->getElementOffset(cast<ConstantInt>(idx)->getZExtValue());
      continue;
    }
    uint64_t size = I.getSequentialElementStride(DL).getFixedValue();
    if (auto *ci = dyn_cast<ConstantInt>(idx)) {
      k += size * ci->getValue().sextOrTrunc(64).getZExtValue();
      continue;
    }
    Operand ix = ctx.operand(idx);
    if (!ix.handle) {
      Value *v = B.CreateSExtOrTrunc(ix.v, I64);
      addClassical(size == 1 ? v : B.CreateMul(v, ConstantInt::get(I64, size)));
      continue;
    }
    Value *r = ix.v;
    RailType w = railTypeOf(idx->getType());
    if (w.bits != 64) {
      abi::TemplateSpec cast;
      cast.op = w.bits < 64 ? "sext" : "trunc";
      cast.w = w;
      cast.to = w64;
      r = ctx.emitTemplate(cast, {Operand{r, true}});
    }
    if (size != 1) {
      abi::TemplateSpec mul;
      mul.op = "mul";
      mul.w = w64;
      mul.shape = "hl";
      r = ctx.emitTemplate(mul, {Operand{r, true}, Operand{ConstantInt::get(I64, size), false}});
    }
    addRail(r);
  }
  if (constant)
    classical = classical ? B.CreateAdd(classical, ConstantInt::get(I64, constant)) : ConstantInt::get(I64, constant);
  if (tailConstant)
    tail = tail ? B.CreateAdd(tail, ConstantInt::get(I64, tailConstant)) : ConstantInt::get(I64, tailConstant);
  if (tail) {
    abi::TemplateSpec add;
    add.op = "add";
    add.w = w64;
    add.shape = "hl";
    rail = ctx.emitTemplate(add, {Operand{rail, true}, Operand{tail, false}});
  }
  if (lit) {
    Value *off = chainOffset(ctx, G.getPointerOperand(), lit);
    if (classical)
      off = B.CreateAdd(off, classical);
    Value *litV = classicalAddress(ctx, ctx.operand(lit).v);
    if (!rail)
      return Operand{B.CreateAdd(litV, off), false};
    abi::TemplateSpec add;
    add.op = "add";
    add.w = w64;
    add.shape = "hl";
    if (auto *k = dyn_cast<ConstantInt>(off); !k || !k->isZero())
      rail = ctx.emitTemplate(add, {Operand{rail, true}, Operand{off, false}});
    return Operand{ctx.emitTemplate(add, {Operand{rail, true}, Operand{litV, false}}), true};
  }
  if (base.handle) {
    if (rail) {
      abi::TemplateSpec add;
      add.op = "add";
      add.w = w64;
      rail = ctx.emitTemplate(add, {base, Operand{rail, true}});
    } else {
      rail = base.v;
    }
  }
  if (!rail)
    return Operand{classical ? classical : ConstantInt::get(I64, 0), false};
  if (!classical)
    return Operand{rail, true};
  if (auto *k = dyn_cast<ConstantInt>(classical); k && k->isZero())
    return Operand{rail, true};
  abi::TemplateSpec add;
  add.op = "add";
  add.w = w64;
  add.shape = "hl";
  return Operand{ctx.emitTemplate(add, {Operand{rail, true}, Operand{classical, false}}), true};
}

} // namespace

Value *mem(LoweringContext &ctx) {
  BasicBlock &E = ctx.out().getEntryBlock();
  for (Instruction &I : E)
    if (auto *c = dyn_cast<CallInst>(&I); c && c->getCalledFunction() && c->getCalledFunction()->getName() == "__cq_mem")
      return c;
  IRBuilder<> B(&E, E.getFirstInsertionPt());
  return B.CreateCall(abi::declareHost(ctx.M, abi::Host::Mem));
}

namespace {

Operand addressOf(LoweringContext &ctx, const Value *p) {
  if (ctx.bound(p)) {
    Operand o = ctx.operand(p);
    return o.handle ? o : Operand{classicalAddress(ctx, o.v), false};
  }
  if (auto *G = dyn_cast<GEPOperator>(p))
    return gepAddress(ctx, *G);
  if (auto *AC = dyn_cast<AddrSpaceCastOperator>(p))
    return addressOf(ctx, AC->getPointerOperand());
  internalError("bus: the address of a pointer with no value in the new IR", p);
}

// Rule 20: no object is known for p. p is reached inside the function, through getelementptr, addrspacecast, phi and
// select, from an inttoptr, or from a classical pointer that a quantum phi or select takes as a literal or seed while
// that pointer's own classical chain has a getelementptr without inbounds (cq-jewvy). A getelementptr whose base is
// already a rail is rail arithmetic and keeps the bound.
bool unbound(LoweringContext &ctx, const Value *p) {
  SmallPtrSet<const Value *, 8> seen[2];   // [minted]: v is a classical value a quantum merge takes in
  SmallVector<std::pair<const Value *, bool>, 8> work{{p, false}};
  while (!work.empty()) {
    auto [v, m] = work.pop_back_val();
    bool minted = m;
    if (!seen[minted].insert(v).second)
      continue;
    if (auto *O = dyn_cast<Operator>(v); O && O->getOpcode() == Instruction::IntToPtr)
      return true;
    auto push = [&](const Value *in) { work.push_back({in, minted || !ctx.T.isQuantum(in, ctx.S)}); };
    if (auto *G = dyn_cast<GEPOperator>(v)) {
      if (minted && !G->isInBounds())
        return true;
      work.push_back({G->getPointerOperand(), minted});
    } else if (auto *AC = dyn_cast<AddrSpaceCastOperator>(v)) {
      work.push_back({AC->getPointerOperand(), minted});
    } else if (auto *Ph = dyn_cast<PHINode>(v)) {
      for (const Value *in : Ph->incoming_values())
        push(in);
    } else if (auto *S = dyn_cast<SelectInst>(v)) {
      push(S->getTrueValue());
      push(S->getFalseValue());
    }
  }
  return false;
}

// BACKEND_ABI §1.10 No object: __cq_unbound(r) once, right after the address rail r is formed (so before every access
// at it, on every path).
void announceUnbound(LoweringContext &ctx, const Value *p, Value *r) {
  if (!unbound(ctx, p))
    return;
  for (User *u : r->users())
    if (auto *c = dyn_cast<CallInst>(u); c && c->getCalledFunction() && c->getCalledFunction()->getName() == "__cq_unbound")
      return;
  IRBuilder<> B(ctx.M.getContext());
  // cq-wbboy: by iterator, so a phi of a block not yet ended is followed by the block's end (a dereferenced end() is the
  // list sentinel, whose bytes past the node were read as the call's !dbg).
  if (auto *I = dyn_cast<Instruction>(r))
    B.SetInsertPoint(I->getParent(), isa<PHINode>(I) ? I->getParent()->getFirstInsertionPt() : std::next(I->getIterator()));
  else
    B.SetInsertPoint(&ctx.out().getEntryBlock(), ctx.out().getEntryBlock().getFirstInsertionPt());
  B.CreateCall(abi::declareHost(ctx.M, abi::Host::Unbound), {r});
}

} // namespace

Operand address(LoweringContext &ctx, const Value *p, bool access) {
  Operand o = addressOf(ctx, p);
  if (o.handle && access)
    announceUnbound(ctx, p, o.v);
  return o;
}

Value *accessControl(LoweringContext &ctx) {
  Value *f = ctx.currentFlag();
  return !f && ctx.S.ctl ? ctx.out().getArg(0) : f;
}

void scalarLeaves(const DataLayout &DL, Type *T, uint64_t offset, SmallVectorImpl<Leaf> &out) {
  if (auto *st = dyn_cast<StructType>(T)) {
    const StructLayout *SL = DL.getStructLayout(st);
    for (unsigned i = 0; i < st->getNumElements(); ++i)
      scalarLeaves(DL, st->getElementType(i), offset + SL->getElementOffset(i), out);
    return;
  }
  if (auto *at = dyn_cast<ArrayType>(T)) {
    uint64_t size = DL.getTypeAllocSize(at->getElementType());
    for (uint64_t i = 0; i < at->getNumElements(); ++i)
      scalarLeaves(DL, at->getElementType(), offset + i * size, out);
    return;
  }
  if (auto *vt = dyn_cast<FixedVectorType>(T)) {
    uint64_t size = DL.getTypeStoreSize(vt->getElementType());
    for (unsigned i = 0; i < vt->getNumElements(); ++i)
      out.push_back({vt->getElementType(), offset + i * size});
    return;
  }
  out.push_back({T, offset});
}

Operand offsetAddress(LoweringContext &ctx, Operand addr, uint64_t off) {
  if (!off)
    return addr;
  Value *k = ConstantInt::get(Type::getInt64Ty(ctx.M.getContext()), off);
  if (!addr.handle)
    return Operand{ctx.B().CreateAdd(addr.v, k), false};
  abi::TemplateSpec add;
  add.op = "add";
  add.w = RailType{Kind::Int, 64};
  add.shape = "hl";
  return Operand{ctx.emitTemplate(add, {addr, Operand{k, false}}), true};
}

CallInst *emitLoad(LoweringContext &ctx, Type *T, Operand addr, bool unguarded) {
  Value *m = mem(ctx);
  Value *c = unguarded ? nullptr : accessControl(ctx);
  abi::CoreSpec spec{abi::Core::QramLoad, accessType(ctx.M.getContext(), T), /*ctl=*/c != nullptr, /*hl=*/!addr.handle};
  SmallVector<Value *, 3> args;
  SmallVector<Operand, 3> ops;
  if (c) {
    args.push_back(c);
    ops.push_back(Operand{c, true});
  }
  args.append({m, addr.v});
  ops.append({Operand{m, false}, addr});
  CallInst *call = ctx.emitCore(spec, args);
  ctx.unc().recordBusLoad(call, ops);
  // CR rule 20, BACKEND_ABI §1.10 A pointer load: every pointer-typed bus load announces its result rail, also at a
  // classical address: the cell may hold a note only the pointer rule reads (Stockfish undo_move: st = st->previous).
  if (T->isPointerTy())
    ctx.B().CreateCall(abi::declareHost(ctx.M, abi::Host::Pointer), {call});
  return call;
}

Value *keptControl(LoweringContext &ctx, Value *c, Value *value) {
  if (!c)
    return nullptr;
  if (c == spine::shared(ctx).tripZeroRail)
    return c;   // rule 14: a_0 of a re-rolled loop's chain, not an arm's false edge (91)
  Value *g = ctx.unc().negatedAtomOf(c);
  if (!g)
    return c;
  if (g == value) {
    noteUnbuilt("bus: a kept store of the i1 flag under its own false edge: no X bracket can read it as the value");
    return c;
  }
  return g;
}

bool storesData(const Value *V) {
  SmallVector<const Value *, 8> work{V};
  SmallPtrSet<const Value *, 8> seen;
  while (!work.empty()) {
    const Value *x = work.pop_back_val();
    if (!seen.insert(x).second)
      continue;
    if (x->getType()->isPtrOrPtrVectorTy() || isa<LoadInst, PtrToIntInst, AtomicRMWInst, AtomicCmpXchgInst>(x))
      return false;
    if (auto *P = dyn_cast<PHINode>(x))
      work.append(P->op_begin(), P->op_end());
    else if (auto *S = dyn_cast<SelectInst>(x))
      work.append({S->getTrueValue(), S->getFalseValue()});
    else if (isa<FreezeInst, BitCastInst, ExtractValueInst, ExtractElementInst>(x))
      work.push_back(cast<User>(x)->getOperand(0));
    else if (isa<InsertValueInst, InsertElementInst, ShuffleVectorInst>(x))   // what they pass on unchanged: conservative
      work.append({cast<User>(x)->getOperand(0), cast<User>(x)->getOperand(1)});
  }
  return true;
}

void announceData(LoweringContext &ctx, Value *rail) {
  ctx.B().CreateCall(abi::declareHost(ctx.M, abi::Host::Data), {rail});
}

void emitKeptStore(LoweringContext &ctx, Type *T, Operand addr, Operand value, bool data) {
  LLVMContext &C = ctx.M.getContext();
  RailType w = accessType(C, T);
  Value *v = value.v;
  if (!value.handle) {
    Value *lit = spine::codeAddressAsInt(ctx.B(), v, irTypeOf(C, w));
    CallInst *seed = ctx.emitCore(abi::CoreSpec{abi::Core::Alloc, w}, {lit});
    ctx.unc().recordSeed(seed);
    v = seed;
  }
  Value *m = mem(ctx);
  // cq-4xyix (CR rule 5 Tape region): inside a tape region the store is a gate under its control and nothing else: its
  // value and control rails are not kept, each follows its producer (the store is one of its readers), a seed is freed
  // after it. No X bracket keeps an atom: the store reads the flag itself.
  bool tape = spine::tapeAt(ctx);
  // Rule 8: the false edge is an X bracket on the flag, which rule 5 keeps with the store (95). The flag is the atom's
  // rail itself; under a trip, the rail the trip rail negates (cq-5aus, 55).
  Value *neg = nullptr;
  const Pred &q = ctx.currentPredicate();
  if (!tape && !spine::shared(ctx).tripFlag && !q.isTop())
    neg = ctx.preds().negatedAtomRail(ctx, q);
  if (neg == v)
    neg = nullptr;   // keptControl says so: no bracket can read the flag as the store's value
  Value *c = neg;
  if (!c) {
    Value *flag = accessControl(ctx);
    c = tape ? flag : keptControl(ctx, flag, v);
    if (c != flag)
      neg = c;
  }
  abi::CoreSpec spec{abi::Core::QramStore, w, /*ctl=*/c != nullptr, /*hl=*/!addr.handle};
  SmallVector<Value *, 4> args;
  if (c)
    args.push_back(c);
  args.append({m, addr.v, v});
  // cq-q4ykp: at a classical address too, but not a classical value's seed: the backend derives it as data by its value
  if (data && (addr.handle || value.handle))
    announceData(ctx, v);
  abi::CoreSpec x{abi::Core::NotI1, RailType{Kind::Int, 1}};
  if (neg)
    ctx.emitCore(x, {neg});
  CallInst *call = ctx.emitCore(spec, args);
  if (neg) {
    CallInst *close = ctx.emitCore(x, {neg});
    if (addr.handle)
      ctx.unc().noteUse(ctx.unc().idOf(addr.v), close);   // the address's item may read the flag: never inside the bracket
  }
  if (tape) {
    ctx.unc().noteVersionChange(call);
    return;
  }
  ctx.unc().noteKeptStore(call, v, c);
  // cq-wuzt3 (rules 5, 8, 14; 55): the store reads a kept copy of the rolled trip's predicate phi (noteKeptStore, a carried
  // phi). In trip 0 that predicate is the guard's false-edge flag, whose kept rail is the guard's atom (rule 8's X bracket,
  // as keptControl keeps it in a static trip 0): trip 0's copy is closed by an X, xorc with the classical j == 0.
  spine::Shared &sh = spine::shared(ctx);
  if (c && c == sh.rolledZeroQ && sh.rolledZeroJ && call->getArgOperand(0) != c) {
    Value *f = call->getArgOperand(0);
    IRBuilder<> &B = ctx.B();
    Value *first = B.CreateICmpEQ(sh.rolledZeroJ, Constant::getNullValue(sh.rolledZeroJ->getType()));
    ctx.emitCore(abi::CoreSpec{abi::Core::Xorc, RailType{Kind::Int, 1}}, {f, first});
  }
  ctx.unc().noteVersionChange(call);
}

CallInst *emitLoadUnder(LoweringContext &ctx, Type *T, Operand addr, Value *c) {
  Value *m = mem(ctx);
  abi::CoreSpec spec{abi::Core::QramLoad, accessType(ctx.M.getContext(), T), /*ctl=*/c != nullptr, /*hl=*/!addr.handle};
  SmallVector<Value *, 3> args;
  SmallVector<Operand, 3> ops;
  if (c) {
    args.push_back(c);
    ops.push_back(Operand{c, true});
  }
  args.append({m, addr.v});
  ops.append({Operand{m, false}, addr});
  CallInst *call = ctx.emitCore(spec, args);
  ctx.unc().recordBusLoad(call, ops);
  return call;
}

void emitKeptStoreUnder(LoweringContext &ctx, Type *T, Operand addr, Operand value, Value *c, bool neg, bool data) {
  LLVMContext &C = ctx.M.getContext();
  RailType w = accessType(C, T);
  Value *v = value.v;
  if (!value.handle) {
    Value *lit = spine::codeAddressAsInt(ctx.B(), v, irTypeOf(C, w));
    CallInst *seed = ctx.emitCore(abi::CoreSpec{abi::Core::Alloc, w}, {lit});
    ctx.unc().recordSeed(seed);
    v = seed;
  }
  Value *m = mem(ctx);
  neg = neg && c;
  abi::CoreSpec spec{abi::Core::QramStore, w, /*ctl=*/c != nullptr, /*hl=*/!addr.handle};
  SmallVector<Value *, 4> args;
  if (c)
    args.push_back(c);
  args.append({m, addr.v, v});
  if (data && (addr.handle || value.handle))   // cq-q4ykp, as emitKeptStore
    announceData(ctx, v);
  abi::CoreSpec x{abi::Core::NotI1, RailType{Kind::Int, 1}};
  if (neg)
    ctx.emitCore(x, {c});
  CallInst *call = ctx.emitCore(spec, args);
  if (neg) {
    CallInst *close = ctx.emitCore(x, {c});
    if (addr.handle)
      ctx.unc().noteUse(ctx.unc().idOf(addr.v), close);
  }
  if (!spine::tapeAt(ctx))   // cq-4xyix: inside a tape region the rails follow their producers (emitKeptStore)
    ctx.unc().noteKeptStore(call, v, c);
  ctx.unc().noteVersionChange(call);
}

void lowerLoad(LoweringContext &ctx, LoadInst &L, bool unguarded) {
  if (isBoolCellLoad(ctx, L))
    return lowerBoolCellLoad(ctx, L);
  const DataLayout &DL = ctx.M.getDataLayout();
  Type *T = L.getType();
  Operand addr = address(ctx, L.getPointerOperand());
  if (!T->isAggregateType() && !T->isVectorTy()) {
    spine::bindOperand(ctx, &L, Operand{emitLoad(ctx, T, addr, unguarded), true});
    return;
  }
  SmallVector<Leaf, 4> leaves;
  scalarLeaves(DL, T, 0, leaves);
  SmallVector<Operand, 4> fields;
  for (const Leaf &f : leaves)
    fields.push_back(Operand{emitLoad(ctx, f.type, offsetAddress(ctx, addr, f.offset), unguarded), true});
  ctx.bindFields(&L, fields);
}

void lowerStore(LoweringContext &ctx, StoreInst &S) {
  if (isInPlaceForm(ctx, S))
    return lowerInPlace(ctx, S);
  const DataLayout &DL = ctx.M.getDataLayout();
  Value *V = S.getValueOperand();
  Type *T = V->getType();
  Operand addr = address(ctx, S.getPointerOperand());
  if (!T->isAggregateType() && !T->isVectorTy())
    return emitKeptStore(ctx, T, addr, ctx.operand(V), storesData(V));
  SmallVector<Leaf, 4> leaves;
  scalarLeaves(DL, T, 0, leaves);
  SmallVector<Operand, 4> fields = aggr::flattenResult(ctx, V);
  if (fields.size() != leaves.size())
    noteUnbuilt("bus: a store of an aggregate whose fields are not its scalar leaves (stores the common prefix)", &S);
  for (unsigned i = 0, e = std::min(leaves.size(), fields.size()); i < e; ++i)
    emitKeptStore(ctx, leaves[i].type, offsetAddress(ctx, addr, leaves[i].offset), fields[i],
                  !leaves[i].type->isPointerTy() && storesData(V));
}

// Rule 4: a bus load, the compare and select (or the operation's) templates, a bus store, by rule 5 as if written.
// The operation is the plain opcode: the template is built through the same operand conventions as lowerOpcode's.
void lowerAtomic(LoweringContext &ctx, Instruction &I) {
  LLVMContext &C = ctx.M.getContext();
  auto hl = [&](const char *op, RailType w, Operand a, Operand b) -> Value * {
    abi::TemplateSpec s;
    s.op = op;
    s.w = w;
    if (!a.handle && b.handle)
      std::swap(a, b);
    s.shape = b.handle ? "" : "hl";
    return ctx.emitTemplate(s, {a, b});
  };
  if (auto *X = dyn_cast<AtomicCmpXchgInst>(&I)) {
    Type *T = X->getCompareOperand()->getType();
    RailType w = accessType(C, T);
    Operand addr = address(ctx, X->getPointerOperand());
    CallInst *old = emitLoad(ctx, T, addr);
    Operand cmp = ctx.operand(X->getCompareOperand()), nv = ctx.operand(X->getNewValOperand());
    abi::TemplateSpec eq;
    eq.op = "icmp";
    eq.pred = "eq";
    eq.w = w;
    eq.shape = cmp.handle ? "" : "hl";
    Value *ok = ctx.emitTemplate(eq, {Operand{old, true}, cmp});
    abi::TemplateSpec sel;
    sel.op = "select";
    sel.w = w;
    sel.shape = nv.handle ? "" : "lh";
    Value *res = ctx.emitTemplate(sel, {Operand{ok, true}, nv, Operand{old, true}});
    emitKeptStore(ctx, T, addr, Operand{res, true});
    ctx.bindFields(X, {Operand{old, true}, Operand{ok, true}});
    return;
  }
  auto *R = dyn_cast<AtomicRMWInst>(&I);
  if (!R)
    internalError("bus: lowerAtomic of an instruction that is neither cmpxchg nor atomicrmw", &I);
  using Op = AtomicRMWInst::BinOp;
  Op op = R->getOperation();
  if (op == Op::Add || op == Op::Sub || op == Op::Xor)
    return lowerInPlaceRMW(ctx, *R);
  Type *T = R->getValOperand()->getType();
  RailType w = accessType(C, T);
  Operand addr = address(ctx, R->getPointerOperand());
  CallInst *old = emitLoad(ctx, T, addr);
  Operand val = ctx.operand(R->getValOperand());
  Operand oldOp{old, true};
  Value *res;
  switch (op) {
  case Op::Xchg:
    emitKeptStore(ctx, T, addr, val, storesData(R->getValOperand()));
    spine::bindOperand(ctx, R, oldOp);
    return;
  case Op::And: res = hl("and", w, oldOp, val); break;
  case Op::Or: res = hl("or", w, oldOp, val); break;
  case Op::Nand: {
    Value *a = hl("and", w, oldOp, val);
    res = hl("xor", w, Operand{a, true}, Operand{Constant::getAllOnesValue(T), false});
    break;
  }
  case Op::Max: res = hl("smax", w, oldOp, val); break;
  case Op::Min: res = hl("smin", w, oldOp, val); break;
  case Op::UMax: res = hl("umax", w, oldOp, val); break;
  case Op::UMin: res = hl("umin", w, oldOp, val); break;
  case Op::FAdd: res = hl("fadd", w, oldOp, val); break;
  case Op::FSub: {
    abi::TemplateSpec s;
    s.op = "fsub";
    s.w = w;
    s.shape = val.handle ? "" : "hl";
    res = ctx.emitTemplate(s, {oldOp, val});
    break;
  }
  case Op::FMax: res = hl("fmax", w, oldOp, val); break;
  case Op::FMin: res = hl("fmin", w, oldOp, val); break;
  default:
    internalError("bus: an atomicrmw operation clang 19 does not emit for C (CR rule 25, §0)", R);
  }
  emitKeptStore(ctx, T, addr, Operand{res, true}, /*data=*/true);   // computed (and, or, min, fadd, ...)
  spine::bindOperand(ctx, R, oldOp);
}

} // namespace cq::bus
