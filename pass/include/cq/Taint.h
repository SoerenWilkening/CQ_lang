// Frozen interface (cq-arch, with owner amendment A1 of 2026-10-27 and freeze bead cq-k1w).
// Changes only under cq-arch's freeze rule.
#pragma once

#include <functional>
#include <memory>
#include <optional>
#include <vector>

#include "cq/Abi.h"
#include "cq/Common.h"
#include "llvm/ADT/DenseMap.h"
#include "llvm/ADT/DenseSet.h"
#include "llvm/ADT/ArrayRef.h"
#include "llvm/ADT/STLFunctionalExtras.h"
#include "llvm/ADT/SmallVector.h"
#include "llvm/IR/BasicBlock.h"
#include "llvm/IR/Function.h"
#include "llvm/IR/InstrTypes.h"
#include "llvm/IR/Instruction.h"
#include "llvm/IR/Instructions.h"
#include "llvm/IR/Module.h"
#include "llvm/Support/raw_ostream.h"

// Taint.h  (rule 3; rule 20 Host-resident)
namespace llvm {
class Loop;
class ScalarEvolution;
} // namespace llvm

namespace cq {

// CR rule 2: every path of the source function from the definition of v to a return passes a cq_measure of v (or `also`, a
// measuring call). A branch isQuantum holds of is no choice: its arms all run.
bool measuredOnEveryPath(llvm::function_ref<bool(const llvm::Value *)> isQuantum, const llvm::Value *v,
                         const llvm::Instruction *also = nullptr);
// CR rule 2, "Collapse is static" (cq-8nj3o, cq-yjbwv): is v measured on EVERY path reaching the point just before `at` in `bb`
// (`at` nullptr: the end of `bb`)? Every path of the source function from v's definition (an argument: the entry) to that point
// passes a cq_measure of v (or `also`, a measuring call) first. A measurement inside a quantum arm runs unconditionally at its
// program point, so a quantum branch (isQuantum of its condition) whose region measures v on every path through it passes the
// measurement for a point outside the region, and for a point inside it when the measuring block is linearized before the
// point's (the spine's walk order); a classical branch is a choice. Taint (a read's taint) and the spine (a rail's
// outcome at the instruction lowered) both decide by this one predicate.
bool measuredBefore(llvm::function_ref<bool(const llvm::Value *)> isQuantum, const llvm::Value *v,
                    const llvm::BasicBlock *bb, const llvm::Instruction *at, const llvm::Instruction *also = nullptr);
struct Specialization { llvm::Function *F; Mask mask; bool ctl = false, pure = false;
                        std::vector<uint64_t> bounds; bool isEntry() const;
                        // Rule 19: the own symbol or its _pure clone, the form its twin recomputes through: an integer
                        // result is ONE rail (the handle in the C return type), never a coerced struct's fields.
                        bool wholeIntResult() const;
                        // cq-qc70 (CR §1.4): boundFormals[i] is the formal index bounds[i] bounds (a clone's
                        // name spells only the values; the clone table is keyed by the fields).
                        std::vector<unsigned> boundFormals;
                        // §1.4: the block form of a variadic function (its fixed formals, then ONE classical ptr, digit
                        // 0) or the plain-ptr form of a function with a byval formal; spelled by the grammar with the
                        // all-zero mask too, never the own symbol.
                        bool plain = false;
                        // §1.4: the table clone _t / _t_ctl: every scalar formal a handle, then the cutoff K as a
                        // classical i32, every result a handle (rule 19). Reached through a row of the clone table only.
                        bool table = false;
                        // §1.4, rule 23 (owner 2026-11-12, cq-a9ij3): the caller's rounding mode as a trailing parameter of a
                        // body that rounds in the dynamic mode: 0 none (the literal 0 of the chain's root, or 82's classical
                        // mode parameter), 1 `_rm` (a classical i32), 2 `_rmq` (a mode rail; every result a rail). Never the
                        // own symbol when set, the all-zero mask included.
                        uint8_t rm = 0;
                        // cq-4xyix (CR rule 5 Tape region): the `_keep` clone, reached from inside a tape region (a call
                        // between the markers, or any call of a `_keep` clone): its stores and overtaken load copies are
                        // lowered as inside a region. Never the own symbol.
                        bool tape = false; };
struct TaintOptions { std::vector<abi::CloneSpec> roots;   // library-build and stress roots
                      std::vector<std::string> listed;    // rule 27: the bodiless functions the root lists name
                      // Library build: the roots whose C function the host library already provides (a C library
                      // function lowered from the bundle): the library exports their clones, never their own symbol.
                      std::vector<std::string> hostRoots;
                      // Rules 14, 19 (cq-m8biu): a function's K (loops::resolveK with the pass's K flags) and a quantum-exit
                      // loop's cutoff bound B (loops::exits::cutoffBound) in a specialization, for the kept-a_K test of the
                      // _ctl choice. Set by the pass; unset (the checker's oracle links taint without loops-cutoff) no loop
                      // counts as keeping its a_K.
                      std::function<unsigned(const llvm::Function &)> kOf;
                      std::function<std::optional<uint64_t>(const llvm::Loop &, llvm::ScalarEvolution &,
                                                            const Specialization &)> boundOf; };
// Rule 23, a fenv call's object: the confined alloca (host-resident, its quantum part SSA), a constant (an empty part),
// or memory (the whole environment in its own bytes).
enum class FenvObject { Confined, Constant, Memory };
FenvObject fenvObjectKind(const llvm::Value *ptr);
class TaintInfo {
public:
  // eff-fenv's answer per specialization (Fenv.cpp carriesEnvImpl), kept for the life of this result.
  mutable llvm::DenseMap<const Specialization *, bool> carriesEnvMemo;
  bool isQuantum(const llvm::Value *, const Specialization &) const;
  llvm::SmallVector<bool, 4> fieldMask(const llvm::Value *, const Specialization &) const;
  bool isTainted(const llvm::Function &) const;   // Q2: F is rewritten (not its own lowering)
  // Rule 19, §1.4: F has a clone of any kind, a table clone included (its body is read by a construct()).
  bool hasClone(const llvm::Function &) const;
  // A1: control dependence on tainted terminators is taint's answer (rules 3, 9, 20).
  bool controlTainted(const llvm::BasicBlock *, const Specialization &) const;
  // Rule 24: is this volatile load or store observable? Not when its pointer operand is, through getelementptrs with
  // untainted indices, an alloca or an internal global whose every use is, through such getelementptrs, a load or a
  // store through it.
  bool observableVolatile(const llvm::Instruction &access, const Specialization &) const;
  // Rules 19, 24: nothing loads the object ptr points into; an unobservable volatile store there (a dead local) is nothing.
  static bool neverLoaded(const llvm::Value *ptr);
  // The same per function, in every specialization of it, for rule 5's static writes-memory property.
  bool deadVolatileStore(const llvm::Instruction &) const;
  llvm::ArrayRef<Specialization> specializations() const;
  const Specialization *calleeSpecialization(const llvm::CallBase &, const Specialization &caller) const;
  // Rules 2, 18 (cq-6r6sy): can F's formal `idx` reach a cq_measure_* call by being passed on (through freeze) as an actual of
  // direct calls? Necessary for calls::measuresFormal and spine's formalMeasured, which walk only such edges: false lets
  // them answer false at once. Computed once from the module (the originals' bodies do not change while lowering).
  bool formalMayReachMeasure(const llvm::Function &F, unsigned idx) const;
  mutable std::optional<llvm::DenseSet<std::pair<const llvm::Function *, unsigned>>> measureReach;
  // cq-s2zz (CR rule 19): every candidate taint lifted for an indirect call (or raise's handlers), in its
  // candidate order: the candidate function and its specialization (nullptr: the candidate's untainted,
  // in-place one, an ordinary call; a declaration's is its rule 27 declared clone).
  llvm::SmallVector<std::pair<llvm::Function *, const Specialization *>, 4>
  calleeCandidates(const llvm::CallBase &, const Specialization &caller) const;
  bool resultQuantum(const Specialization &, unsigned field) const;   // per-clone record (rule 18)
  // Rule 20 Host-resident (a)/(b), per specialization (asked per clone): `obj` is an alloca of S.F or a global.
  bool hostResident(const llvm::Value *obj, const Specialization &) const;
  // The host-resident object `access`'s pointer operand reaches through getelementptrs with untainted indices only,
  // else nullptr (rule 20: no pointer is otherwise resolved).
  const llvm::Value *hostObjectOf(const llvm::Instruction &access, const Specialization &) const;
  const llvm::Value *hostObjectOf(const llvm::Value *ptr, const Specialization &) const;
  // Rule 16 Ordinary host call: is the call `called after an event` or preceded by one (least fixpoint)?
  bool afterEvent(const llvm::CallBase &, const Specialization &) const;
  // Rule 19: _ctl needed (anything but templates on SSA values, itself or through callees).
  bool needsCtl(const llvm::Function &) const;
  // Rule 16: the call of a bodiless callee is an effect entry of S (a format entry included). Every other call of a
  // bodiless callee in no other class of rule 16 is the ordinary host call or, listed, rule 27's.
  bool isEffectEntry(const llvm::CallBase &, const Specialization &) const;
  // Rule 27: F has no body and a root list names it (its calls with a rail among their actuals are its declared clone).
  bool listedRoot(const llvm::Function &) const;
  // Rule 27 (owner ruling 2026-11-20): CB, in S, is a call of a listed function with a rail among its actuals: its declared
  // clone. A call of one with every actual classical is the C symbol's, a host call (rule 16).
  bool declaredCall(const llvm::CallBase &, const Specialization &) const;
  // Rule 27, library build: F has a body, is externally visible and a root list names it: its table clone, the _ctl
  // form and their twins are exported, so a module that only declares F reaches them by name.
  bool exportedRoot(const llvm::Function &) const;
  // An exported root whose own symbol the host library provides (-cq-host-roots).
  bool hostRoot(const llvm::Function &) const;
  // Rule 18: the clone of S loads from the bus, itself or through a callee (its call is a load for rule 5).
  bool loadsBus(const Specialization &) const;
  // Rule 23 (cq-ndwfr): the environment facts that may be quantum at S's entry, joined over its callers: bit 0 the
  // mode, bit 1 the flags. A clear bit is a fact every caller holds classically (an empty flags rail, a literal mode).
  uint8_t fenvAtEntry(const Specialization &) const;
  // Rule 18 with rulings Q3: S has a tainted measurement or reads the result rail of an effect entry, itself or through
  // a callee: no twin. Writing memory (bus::writesMemory) is the third reason.
  bool noTwinByEffects(const Specialization &) const;
  // Rule 18, §1.4: some call reads the clone's result other than by a measurement of that very rail (a table clone always):
  // its twin runs.
  bool needsTwin(const Specialization &) const;
  void print(llvm::raw_ostream &) const;                               // -cq-dump-taint
  // K1: storage owned by module taint; computeTaint builds it.
private:
  struct Impl; std::shared_ptr<Impl> impl;
  friend TaintInfo computeTaint(llvm::Module &, const TaintOptions &);
};
TaintInfo computeTaint(llvm::Module &, const TaintOptions &);
// Rule 27 (owner ruling 2026-11-20): the masks of the table clones a lowered library exports for a root of function type
// FT, from the signature alone: one digit per scalar leaf of the fixed formals, then a variadic function's block digit 0.
// At most 5 leaves: every mask; more: one mask per set of the leaf classes pointer, integer, floating point. The all-zero
// mask is among them (spelled with _t it is a clone, not the own symbol).
std::vector<Mask> tableMasks(llvm::FunctionType *FT);
// ... and the one a declared clone's call takes: the fewest quantum digits covering `quantum` (one entry per scalar leaf
// of the fixed formals, true where the actual is a rail); none true but blockRail (a variadic actual is a rail): all-ones.
Mask declaredMask(llvm::FunctionType *FT, llvm::ArrayRef<bool> quantum, bool blockRail = false);
}
