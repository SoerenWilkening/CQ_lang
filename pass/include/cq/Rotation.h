// Frozen interface (cq-arch). Changes only under cq-arch's freeze rule.
#pragma once

#include "cq/Lowering.h"
#include "llvm/IR/Instructions.h"

// Rotation.h  (rules 10, 11, 15)
namespace cq::rot {
// flag nullptr: the current quantum predicate's flag, built only where a gate needs it (cq-810fs: under NOT g for one
// quantum atom g, an Ry is rule 8's X bracket on g's rail where nothing recorded reads g inside the bracket).
void lowerControlledTheta(LoweringContext &, llvm::CallInst &cqTheta, llvm::Value *flag);
void lowerStatePrepMerge(LoweringContext &, llvm::PHINode &);
void lowerQuantumAngleTheta(LoweringContext &, llvm::CallInst &cqTheta, llvm::Value *flagOrNull);
void lowerQuantumAnglePhase(LoweringContext &, llvm::CallInst &cqPhi, llvm::Value *flagOrNull);
}
