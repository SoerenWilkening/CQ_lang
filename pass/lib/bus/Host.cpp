// Rule 20 Host-resident: an access whose pointer operand is, through getelementptrs with untainted indices only, a
// host-resident object stays the plain LLVM instruction: a load in any scope, a store when no quantum predicate is in
// scope at the access. Under a quantum predicate the load reads 0 where its range is not inside the object.
#include "cq/Abi.h"
#include "cq/Bus.h"
#include "cq/Predicate.h"
#include "llvm/IR/Constants.h"
#include "llvm/IR/Instructions.h"
#include "llvm/IR/Operator.h"

using namespace llvm;

namespace cq::bus {
bool hostAccess(LoweringContext &ctx, const llvm::Instruction &access) {
  if (!ctx.T.hostObjectOf(access, ctx.S))
    return false;
  return isa<LoadInst>(access) || (!ctx.T.controlTainted(access.getParent(), ctx.S) && !ctx.S.ctl);
}

void totalizeHostLoad(LoweringContext &ctx, const Instruction &orig, LoadInst &copy) {
  if (!ctx.T.controlTainted(orig.getParent(), ctx.S) && !ctx.S.ctl)
    return;
  const DataLayout &DL = ctx.M.getDataLayout();
  Value *p = copy.getPointerOperand();
  Value *base = p;
  while (auto *G = dyn_cast<GEPOperator>(base))
    base = G->getPointerOperand();
  Type *I64 = Type::getInt64Ty(ctx.M.getContext());
  IRBuilder<> &B = ctx.B();
  uint64_t S = DL.getTypeStoreSize(copy.getType()).getFixedValue();
  Value *size;
  if (auto *GV = dyn_cast<GlobalVariable>(base))
    size = ConstantInt::get(I64, DL.getTypeAllocSize(GV->getValueType()).getFixedValue());
  else if (auto *A = dyn_cast<AllocaInst>(base))
    size = B.CreateMul(B.CreateZExtOrTrunc(A->getArraySize(), I64),
                       ConstantInt::get(I64, DL.getTypeAllocSize(A->getAllocatedType()).getFixedValue()));
  else
    size = nullptr;   // rule 20 (d): argv/envp memory, whose extent the host knows
  Value *in;
  APInt off(64, 0);
  if (!size) {
    in = B.CreateICmpNE(B.CreateCall(abi::declareHost(ctx.M, abi::Host::ArgvIn), {p, ConstantInt::get(I64, S)}),
                        ConstantInt::get(Type::getInt32Ty(ctx.M.getContext()), 0), "cq.hostin");
  } else if (p->stripAndAccumulateConstantOffsets(DL, off, /*AllowNonInbounds=*/true) == base && isa<ConstantInt>(size)) {
    uint64_t n = cast<ConstantInt>(size)->getZExtValue();
    if (n >= S && off.ule(n - S))
      return;   // constant and in range: the load as it is
    in = ConstantInt::getFalse(ctx.M.getContext());
  } else {
    Value *o = B.CreateSub(B.CreatePtrToInt(p, I64), B.CreatePtrToInt(base, I64), "cq.hostoff");
    in = B.CreateICmpULE(o, B.CreateSub(size, ConstantInt::get(I64, S)), "cq.hostin");
    auto *cs = dyn_cast<ConstantInt>(size);
    if (!cs || cs->getZExtValue() < S)
      in = B.CreateAnd(in, B.CreateICmpUGE(size, ConstantInt::get(I64, S)));
  }
  // One zero cell per loaded type, private and constant.
  std::string name;
  raw_string_ostream os(name);
  os << "__cq_zero.";
  copy.getType()->print(os);
  GlobalVariable *Z = ctx.M.getNamedGlobal(os.str());
  if (!Z)
    Z = new GlobalVariable(ctx.M, copy.getType(), true, GlobalValue::PrivateLinkage,
                           Constant::getNullValue(copy.getType()), os.str());
  if (Z->getAlign().valueOrOne() < copy.getAlign())
    Z->setAlignment(copy.getAlign());
  copy.setOperand(copy.getPointerOperandIndex(), B.CreateSelect(in, p, Z, "cq.hostptr"));
}
}
