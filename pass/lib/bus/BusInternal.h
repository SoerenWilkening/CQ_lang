// Private to the one bus (pass/lib/bus): what Bus.cpp, InPlace.cpp, Version.cpp, Intrinsics.cpp and Alloc.cpp share.
#pragma once

#include "cq/Abi.h"
#include "cq/Bus.h"
#include "llvm/ADT/SmallVector.h"
#include "llvm/IR/Attributes.h"

#include <optional>

namespace cq::bus {

// Rule 5: the predicate a bus access is `_controlled` under at the instruction being lowered (an arm flag, a trip
// predicate, a _ctl clone's formal); nullptr when none is in scope.
llvm::Value *accessControl(LoweringContext &);

// Rule 20 Store size: one access per scalar leaf (vector lane, aggregate scalar field) at its DataLayout offset.
struct Leaf { llvm::Type *type; uint64_t offset; };
void scalarLeaves(const llvm::DataLayout &, llvm::Type *, uint64_t offset, llvm::SmallVectorImpl<Leaf> &);

// `addr` + off: the classical sum, or add_i64_hl into a fresh address rail (rule-5 garbage). No add at off 0.
Operand offsetAddress(LoweringContext &, Operand addr, uint64_t off);

// One qram_load_<W>[_hl][_controlled] at addr, recorded (Uncompute::recordBusLoad). T is the leaf's type (a ptr is i64).
// `unguarded` takes no control, whatever predicate is in scope (rule 24).
llvm::CallInst *emitLoad(LoweringContext &, llvm::Type *T, Operand addr, bool unguarded = false);
// One kept qram_store_<W>[_hl][_controlled] of `value` at addr (a classical value first the seed alloc_<W>), noted
// (Uncompute::noteKeptStore). Rule 5 sentence 3. `data`: the value rail is announced first, __cq_data (CR rule 20,
// BACKEND_ABI §1.10 Data), at a classical address too unless the value is classical (cq-q4ykp).
void emitKeptStore(LoweringContext &, llvm::Type *T, Operand addr, Operand value, bool data = false);
// The same two under an explicit control rail `c` (nullptr: none) in place of the predicate in scope; the kept store keeps
// c as its control, and `neg` true puts the store under NOT c (rule 8: an X bracket on c around the store).
llvm::CallInst *emitLoadUnder(LoweringContext &, llvm::Type *T, Operand addr, llvm::Value *c);
void emitKeptStoreUnder(LoweringContext &, llvm::Type *T, Operand addr, Operand value, llvm::Value *c, bool neg,
                        bool data = false);
// CR rule 20 Data: the stored IR value V is computed: not a pointer, and nothing it may pass on unchanged (through phi,
// select, freeze, a bitcast or an aggregate/vector insert or extract) is a load, an atomic's old value or a ptrtoint.
bool storesData(const llvm::Value *V);
// __cq_data(rail), at any address (cq-q4ykp): a cell is noted by what was last written into it, a classical address too.
void announceData(LoweringContext &, llvm::Value *rail);
// A template no Uncompute item undoes (Intrinsics.cpp): the caller undoes it (undoRaw: its _unc, then the free) or keeps it.
llvm::CallInst *rawTemplate(LoweringContext &, const abi::TemplateSpec &, llvm::ArrayRef<llvm::Value *>);
void undoRaw(LoweringContext &, const abi::TemplateSpec &, llvm::CallInst *fwd);
// The rail that stays as a kept store's control (rule 5) when the control in scope is `c`: the IR's flag g where c is
// g's false edge, read inside an X bracket around the store (rule 8, cq-5aus); else c. nullptr when c is.
llvm::Value *keptControl(LoweringContext &, llvm::Value *c, llvm::Value *value);

// A call of the CQ.h surface (cq_theta, cq_measure, cq_phi, the invert markers): no bus access.
bool isSurfaceCall(const llvm::CallBase &);

// Rule 5 In-place form (InPlace.cpp): is this store the end of the form? A store that is lowers there; every other
// store is the kept store.
bool isInPlaceForm(LoweringContext &, const llvm::StoreInst &);
void lowerInPlace(LoweringContext &, llvm::StoreInst &);
// Rule 4: an atomicrmw add, sub or xor: the in-place form, its result a plain load before the swap-out.
void lowerInPlaceRMW(LoweringContext &, llvm::AtomicRMWInst &);
// Rule 5 Width casts: a load of a _Bool cell used as i1 is ONE access at i1.
bool isBoolCellLoad(LoweringContext &, const llvm::LoadInst &);
void lowerBoolCellLoad(LoweringContext &, llvm::LoadInst &);

// LLVM's range facts of an integer value: its unsigned upper bound, when it has one (rule 16, rule 22).
std::optional<uint64_t> rangeBound(LoweringContext &, const llvm::Value *);
// Rule 16: an allocation by the declaration's allockind, or by name (malloc, calloc, aligned_alloc, realloc, free).
llvm::AllocFnKind hostAllocKind(const llvm::Function &);

// Rule 22: one copy. `length` is a rail (a quantum-length copy: one p_j per byte) or classical; `trips` the classical
// trip count of both loops (the length itself, min(K2, B), or realloc's new block size). `ctl` the predicate in scope.
struct CopySpec {
  Operand dst, src, length;
  llvm::Value *trips = nullptr, *ctl = nullptr;
  llvm::Instruction *at = nullptr;
};
void emitCopy(LoweringContext &, const CopySpec &);
}
