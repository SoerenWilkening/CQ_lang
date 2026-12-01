// Private to module taint (cq-w0-taint). The storage behind TaintInfo (K1) and the analysis state.
//
// Lattice. Every SSA value carries a lane vector (Lanes): an integer leaf of width W has
// max(1, ceil(W/8)) byte lanes, a floating-point leaf one lane, a pointer leaf one lane (rule 3: one 64-bit
// address rail), aggregates and vectors the concatenation of their leaves. A lane is 1 iff that part of the
// value depends on a cq_theta result or a bus load (rule 3). Byte lanes are what lets an ABI-coerced struct
// (159: { int, int } as i64) keep one taint bit per field through zext/shl/or/lshr/trunc packing.
//
// The whole module is iterated to one fixed point (specializations, host-residency); computeTaint is a pure
// function of the module: every piece of state lives in one Impl it builds from scratch.
#pragma once

#include <deque>
#include <map>
#include <memory>
#include <optional>
#include <set>
#include <string>
#include <vector>

#include "DeadEnd.h"
#include "cq/Taint.h"
#include "llvm/ADT/BitVector.h"
#include "llvm/ADT/DenseMap.h"
#include "llvm/ADT/SmallPtrSet.h"
#include "llvm/ADT/DenseSet.h"
#include "llvm/ADT/MapVector.h"
#include "llvm/ADT/SmallBitVector.h"
#include "llvm/ADT/SmallVector.h"
#include "llvm/ADT/StringMap.h"
#include "llvm/Analysis/AssumptionCache.h"
#include "llvm/Analysis/LoopInfo.h"
#include "llvm/Analysis/ScalarEvolution.h"
#include "llvm/Analysis/PostDominators.h"
#include "llvm/Analysis/TargetLibraryInfo.h"
#include "llvm/IR/DataLayout.h"
#include "llvm/IR/Dominators.h"
#include "llvm/IR/Instructions.h"

namespace cq::taintimpl {

using Lanes = llvm::SmallBitVector;

struct FnInfo {
  std::unique_ptr<llvm::DominatorTree> DT;
  std::unique_ptr<llvm::PostDominatorTree> PDT;
  std::unique_ptr<llvm::LoopInfo> LI;
  // cq-m8biu: SCEV for the cutoff bound B of a quantum-exit loop (rule 14), made on first use.
  std::unique_ptr<llvm::AssumptionCache> AC;
  std::unique_ptr<llvm::TargetLibraryInfo> TLI;
  std::unique_ptr<llvm::ScalarEvolution> SE;
  // Direct control dependence: block -> the branching blocks it is control dependent on. An edge into
  // a dead end does not restrict its siblings (cq-820w, rule 16): a block that reaches a return is
  // control dependent on A only through A's successors that reach a return too.
  cq::taint_detail::DeadEnds dead;
  llvm::DenseMap<const llvm::BasicBlock *, llvm::SmallVector<const llvm::BasicBlock *, 2>> cdParents;
  std::vector<const llvm::BasicBlock *> rpo;
  // The spine's walk order L (spine/Construct.cpp Walker::plan: reverse post-order, successors visited last to first),
  // the order in which a quantum branch's arms are linearized (rules 8, 9; cq-ndwfr).
  llvm::DenseMap<const llvm::BasicBlock *, unsigned> walk;
  // isPotentiallyReachable(rpo[i], rpo[j]) by i * rpo.size() + j, asked once per pair: the CFG, DT and LI are fixed for
  // one computeTaint and Analyzer::analyze asks every pair in every round (cq-k4l4z's SQLite run: 98% of the time).
  // walkAt[i]: walk position of rpo[i], filled with the reachability bits on first need.
  std::vector<unsigned> walkAt;
  llvm::BitVector reachKnown, reachVal;
  // cq-z6q1: per (loop header, exiting block), whether SCEV computes the exit's count (exitCountKnown).
  std::map<std::pair<const llvm::BasicBlock *, const llvm::BasicBlock *>, bool> exitKnown;
  // cq-s7c4: per (classical disjunct of a quantum exit test, exit polarity), exitCondCountKnown.
  std::map<std::pair<const llvm::Value *, bool>, bool> condKnown;
  // cq-bxc4: per join J, per predecessor P, the branching blocks the edge P -> J is (transitively)
  // control dependent on within the paths that end in J (Analyzer::joinEdgeCD). Structural only.
  llvm::DenseMap<const llvm::BasicBlock *,
                 llvm::DenseMap<const llvm::BasicBlock *, llvm::SmallVector<const llvm::BasicBlock *, 4>>>
      joinEdgeCD;
};

// Rule 23 environment state (cq-pu8b). Two facts: MODE (the rounding mode is a rail) and FLAGS (the
// exception-flags rail is not empty), each a may-fact joined by OR over predecessors and callers.
// Within a specialization a state is symbolic over its entry state E: one nibble per fact (low nibble
// MODE, high nibble FLAGS), bit 0 "set", bit 1 "if E's MODE", bit 2 "if E's FLAGS". The fact holds
// iff bit 0, or bit 1 and E has MODE, or bit 2 and E has FLAGS. Concrete states are two bits
// (1 MODE, 2 FLAGS). Join is bitwise OR in both encodings.
namespace fenvstate {
constexpr uint8_t kIdentity = 0x42;                 // MODE := E.MODE, FLAGS := E.FLAGS
inline uint8_t nib(uint8_t s, unsigned k) { return (s >> (4 * k)) & 0xF; }
inline uint8_t withNib(uint8_t s, unsigned k, uint8_t n) {
  return uint8_t((s & ~(0xF << (4 * k))) | ((n & 0xF) << (4 * k)));
}
inline uint8_t eval(uint8_t s, uint8_t E) {
  uint8_t r = 0;
  for (unsigned k = 0; k < 2; ++k) {
    uint8_t n = nib(s, k);
    if ((n & 1) || ((n & 2) && (E & 1)) || ((n & 4) && (E & 2)))
      r |= uint8_t(1u << k);
  }
  return r;
}
// The callee's exit state X (symbolic over the callee's entry) after the caller's state Y.
inline uint8_t compose(uint8_t X, uint8_t Y) {
  uint8_t r = 0;
  for (unsigned k = 0; k < 2; ++k) {
    uint8_t n = nib(X, k), o = n & 1;
    if (n & 2)
      o |= nib(Y, 0);
    if (n & 4)
      o |= nib(Y, 1);
    r = withNib(r, k, o);
  }
  return r;
}
} // namespace fenvstate

struct SpecState {
  llvm::Function *F = nullptr;
  bool ctl = false, pure = false;
  std::vector<uint64_t> bounds;
  std::vector<unsigned> boundFormals; // cq-qc70: the formal each bound bounds
  bool declared = false; // rule 27: F has no body
  bool inPlace = false;  // all-classical, no flags: the function rewritten in place
  bool plain = false;    // §1.4: the block form / plain-ptr form (Specialization::plain)
  bool table = false;    // §1.4: the table clone (Specialization::table)
  uint8_t rm = 0;        // §1.4, rule 23: 1 _rm, 2 _rmq (Specialization::rm)
  bool tape = false;     // cq-4xyix: the _keep clone (Specialization::tape)
  bool rowOnly = false;  // reached from table clones only (the dump)
  std::vector<Lanes> formal;     // the fixed formals (a variadic clone's block is the mask's last digit 0)
  std::vector<llvm::Type *> formalTy;
  std::string key;

  llvm::DenseMap<const llvm::Value *, Lanes> lanes;
  llvm::DenseMap<const llvm::BasicBlock *, llvm::SmallVector<const llvm::BasicBlock *, 2>> cdt;
  llvm::DenseSet<const llvm::BasicBlock *> taintedTerm;
  // Loops whose next trip is decided by a tainted terminator (rule 14; grows monotonically).
  llvm::SmallPtrSet<const llvm::Loop *, 4> exitQ;
  Lanes ret;

  bool hasTheta = false, hasPhi = false, hasEffect = false, writesOuter = false;
  bool hasCall = false;   // Q2: a call for rule 19's own-lowering test
  bool busLoad = false, busLoadT = false;   // rule 18: a bus load, itself / transitively
  bool taintedMeasure = false, readsEffect = false, noTwinT = false;   // rule 18, Q3: what forbids a twin besides a write
  bool measuresRail = false;   // rule 19, §1.4: a measurement that is a gate (rule 2: of a value that never was a rail it is no gate)
  bool rotatesPerTrip = false;   // rule 18 (rulings3 F): registers no finite extras list holds, itself / through a result it reads
  // Rule 16: the effect entries (format entries included) of this specialization; the events a later host call of
  // its function may not overtake are these and the calls of callees with an event.
  llvm::DenseSet<const llvm::CallBase *> effectEntries;
  llvm::DenseSet<const llvm::CallBase *> aborts;   // a noreturn call under a quantum predicate
  bool keptAK = false;     // transitively: a quantum-exit loop whose a_K is kept, B > K or no bound (rules 14, 19; cq-m8biu)
  // Rule 23: a <fenv.h> call or a strict constrained op that acts on the HOST environment (its host call writes the host
  // flags or mode). Unguarded under a caller's quantum predicate it would act on every branch: the _ctl test (rule 19).
  bool hostFenv = false;
  bool hasNoreturn = false;   // a noreturn call on any path: an abort event once the clone takes a predicate (rule 19)
  bool hasEventT = false;
  bool quantumStore = false;   // rule 27: a store that can make a cell QUANTUM (§1.3): a rail, an address rail, a predicate
  bool fromTable = false;      // ... reached by name from a table clone (its caller is not in view)
  // Rule 16 noreturn, owner ruling 2026-11-14 (scope of Q7): this specialization is reached after an event on a path inside
  // the lowered code: a table clone (its caller is not in view, CR rule 16), or a call of it by name is preceded by an event
  // in its caller, or its caller is so reached (the least fixpoint). Never because its function is externally visible or
  // address-taken: an unknown caller is no path inside the lowered code.
  bool reachedAfterEvent = false;
  // Rule 20 (b): the allocas of F this specialization demoted (bus-resident); every other is host-resident.
  llvm::SmallPtrSet<const llvm::AllocaInst *, 4> demoted;
  // Rule 20 (c): the globals a user in this specialization's body fails the test for.
  llvm::SmallPtrSet<const llvm::GlobalVariable *, 2> failGlobals;
  // Rule 20 (d): the pointers of F that reach main's argv/envp memory in this specialization (shrinks only), and what a
  // user in its body fails: the whole object, or a local callee's pointer formal passed something else.
  llvm::DenseSet<const llvm::Value *> argvHost;
  bool argvHostInit = false, failArgv = false;
  std::set<std::pair<const llvm::Function *, unsigned>> failFormals;
  // Rule 24: each volatile access of this specialization, read off its pointer operand on the pristine module.
  llvm::DenseMap<const llvm::Instruction *, bool> volObservable;
  bool anyQuantum = false;
  // Rule 23 (cq-pu8b): the floating-point environment as point-wise state (see FenvState below).
  // fenvIn is concrete (the join of every caller's state at its call; 0 for a root), every other
  // state symbolic over it.
  uint8_t fenvIn = 0;
  llvm::DenseMap<const llvm::BasicBlock *, uint8_t> fenvOut; // state at the end of each block
  uint8_t fenvExit = 0;    // join of the states at the returns
  uint8_t fenvWrites = 0;  // facts this specialization (with its callees) may change: 1 mode, 2 flags
  // State before and after each instruction that reads or changes the environment (the dump).
  llvm::DenseMap<const llvm::Instruction *, std::pair<uint8_t, uint8_t>> fenvAt;
  // First-seen order, never pointer hash order: it orders the twins and so the module's functions (cq-fm68i).
  llvm::MapVector<const llvm::CallBase *, llvm::SmallVector<SpecState *, 2>> callees;

  // Post-fixpoint.
  bool reachable = false;
  bool isRoot = false;    // a root of the analysis (an externally reachable in-place spec, a -cq-roots clone)
  bool needsTwin = false;
  bool effectful = false; // transitively: phase, tape, abort (what a twin must not replay)
  bool nonPure = false;   // transitively: rotation, phase, outer store, tape (rule 19 _ctl test)
  std::string mask;
  std::string name;
};

struct LookupKey; // fwd

struct ImplState {
  llvm::Module *M = nullptr;
  const llvm::DataLayout *DL = nullptr;
  TaintOptions opts;
  std::unique_ptr<llvm::TargetLibraryInfoImpl> TLII;
  std::unique_ptr<llvm::TargetLibraryInfo> TLI;

  // Rule 20 (a), rule 24: the host-resident globals, read on the pristine module.
  llvm::DenseSet<const llvm::GlobalVariable *> hostGlobals;
  // Rule 20 (c): the globals a failing user in a clone asked demoted (monotone within one solve).
  llvm::DenseSet<const llvm::GlobalVariable *> demotedGlobals;
  // Rule 20 (d): argv/envp memory bus-resident, and the pointer formals made bus-side (monotone within one solve).
  bool argvDemoted = false;
  std::set<std::pair<const llvm::Function *, unsigned>> demotedFormals;
  std::vector<std::unique_ptr<SpecState>> specs;
  llvm::StringMap<SpecState *> byKey;   // looked up only, never iterated
  std::map<const llvm::Function *, std::unique_ptr<FnInfo>> fns;
  llvm::DenseMap<llvm::Type *, unsigned> laneCount;
  bool changed = false;
  // Rule 16: functions called after an event (the least fixpoint, by name), and whether the module has an event.
  llvm::DenseSet<const llvm::Function *> calledAfter;
  bool moduleHasEvent = false;
  bool quantumMemory = false;   // rule 27: code reached from a root that is no table clone has a quantumStore
  // Rule 23: the concrete environment facts saved into each fenv_t / fexcept_t object (fegetenv,
  // feholdexcept, fegetexceptflag), joined over every save of the same specialization; an object never saved holds
  // none. Per specialization (cq-1bbg): a clone's quantum save never reaches the own symbol's object (principle 1).
  std::map<std::pair<const SpecState *, const llvm::Value *>, uint8_t> fenvSaved;   // key: the spec and the alloca
  // Published result.
  std::vector<Specialization> published;
  std::vector<SpecState *> publishedState;
  llvm::DenseSet<const llvm::Function *> tainted;
  llvm::DenseSet<const llvm::Function *> cloned;   // hasClone
};

} // namespace cq::taintimpl
