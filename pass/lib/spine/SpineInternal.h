// Module spine (cq-w0-construct): private declarations shared by the spine's files.
//
// CONTRACT of LoweringContext (Lowering.h is frozen, so what its callers may rely on is stated here)
//
//  - Values. operand(orig) maps a value of the ORIGINAL function to the new IR: a rail handle
//    (Operand::handle) or a classical value. Constants map to themselves. A quantum value whose rail
//    was measured at a point that dominates the instruction being lowered maps to the classical
//    outcome (rule 2: dominated uses of the measured value denote the outcome). bind(orig, v) binds
//    one field; v is a handle iff taint says orig is quantum. bindFields binds several.
//  - emitTemplate(spec, ops, orig) declares the template (abi::declare), emits the forward call at
//    the builder, RECORDS it in Uncompute (recordTemplate), appends it to every open gate log and
//    binds orig (when given) to the fresh rail. Its result is the fresh rail's handle.
//  - emitCore(spec, args) declares and emits a core gate and appends it to every open gate log. It
//    records NOTHING: the caller records reversible core gates itself (recordSeed, recordCore) and
//    notes non-diagonal ones (noteNonDiagonal).
//  - Uncompute is driven in the OUTPUT point space: noteUse consumers and flushBefore points are
//    instructions of out(). The spine calls flushBefore before a block's real terminator only where
//    no later original instruction can read a rail defined in that block, and flushAtExit at every
//    return of an entry function.
//  - currentPredicate() is the quantum part of the block predicate of the original block being
//    lowered; currentFlag() is preds().flag() of it, nullptr when it is top.
//  - The walker (Construct.cpp) linearizes quantum branches: a br/switch on a quantum condition is
//    handed to pred (lowerBranch) or switch (sw::lowerSwitch), which emit NO terminator; the spine
//    then falls through to the next block of the linear order. Classical terminators stay classical
//    branches with their successors redirected along that order.
//  - A loop that is not purely classical is dispatched as a unit (loops::lowerClassical /
//    loops::lowerCutoff) at its header. On return the builder must sit in the block where the loop's
//    single exit block continues.
//  - lowerInstruction(ctx, I) (cq-ofn6) is dispatch for a loop module lowering its body: I is an
//    original non-phi, non-terminator instruction; for its duration the walker's per-instruction state
//    is set from I (the current instruction, for rule 2 dominance, and currentPredicate() = the quantum
//    part of preds().block(I.getParent())); both are restored on return, so after it the loop module
//    sees its unit's state again. No rule 6 (ruleSixAfter): inside a rule-14 trip the mirror reads
//    every old value. A cq_invert marker is lowered where it stands (rule 17, eff-invert lowerMarker).
//  - lowerInstruction(ctx, I, tripFlag) (cq-99f7) is the same dispatch under a rule-14 trip: tripFlag
//    is an i1 rail the loop module owns and recorded (its trip predicate a_j; nullptr = none, which is
//    the two-argument form). For the call, currentFlag() is tripFlag when the block predicate's quantum
//    part is top, else the conjunction tripFlag & flag(quantum part): a fresh i1 rail (alloc 0, and_i1)
//    the spine mints once per call at the first request and records in Uncompute (recordSeed,
//    recordCore), so it is torn down like any pred flag (rule 9 inner-arm phase, 152). A classical-angle
//    cq_phi is rz_i1 on currentFlag(): rule 12's global-phase deletion never applies under a trip.
//    currentPredicate() is unchanged (the block's quantum part): a consumer that tests it for top to
//    decide "uncontrolled" does not see the trip (cq-hmv1); currentFlag() is the control.
//  - lowerInstruction on an I that is already bound (cq-lx8f) replaces its binding: a rule-14
//    trip re-lowers code (the region form's header test region, before the loop and in the trip). The old rails stay recorded in Uncompute and flush normally.
//  - A quantum phi of a unit's exit block that is unbound when the unit starts and bound when the
//    loop module returns (cq-lx8f: an exit phi it identified with a carried value's final state) is
//    not merged by the walker; it keeps the loop module's binding. Any other phi bound before the
//    walker reaches it is an internal error (bound twice).
//  - rebind(orig, ops) (cq-ofn6) replaces orig's binding, which must exist (internal error
//    otherwise): a loop module rebinds each loop value read after the loop to its exit value (rule 14
//    case 1 copy-out, case 3 captured value). The kinds are the caller's; the old rails stay recorded.
//  - cq_invert (rule 17, §1.3): each marker is dispatched like any call (invert::lowerMarker emits
//    cqrt_invert_begin/_end); the region's code is walked and lowered as anywhere else.
#pragma once

#include <map>
#include <memory>
#include <optional>
#include <functional>
#include <vector>

#include "cq/Calls.h"
#include "cq/Lowering.h"
#include "cq/Loops.h"
#include "cq/Predicate.h"

#include "llvm/ADT/DenseMap.h"
#include "llvm/ADT/DenseSet.h"
#include "llvm/ADT/MapVector.h"
#include "llvm/Analysis/LoopInfo.h"
#include "llvm/Analysis/PostDominators.h"
#include "llvm/IR/Dominators.h"

namespace cq::spine {

// Rule 2 classical collapse: the basis-value history of one rail minted by emitTemplate or by an
// emitCore alloc. `def` is the minting call. A template rail is f(ops) of its record (orig, when the
// template stands for exactly that original instruction, gives the classical recomputation); a seed is
// its alloc literal. `writes` are the in-place XOR-type core gates on it since (not_i1, xor_i1,
// and_i1, or_i1, copy, xorc, controlled forms), in emission order. A non-diagonal gate on it
// (ry, ry_qangle) makes it opaque: its value is no function of basis values.
struct RailHist {
  llvm::CallInst *def = nullptr;
  bool tmpl = false;
  abi::TemplateSpec spec;
  llvm::SmallVector<Operand, 3> ops;
  const llvm::Value *orig = nullptr;
  llvm::Value *seed = nullptr;
  struct Write { abi::CoreSpec spec; llvm::SmallVector<llvm::Value *, 3> args; llvm::CallInst *call; };
  std::vector<Write> writes;
  bool opaque = false;
  llvm::SmallVector<unsigned, 1> neg;   // cq-1lj5r: the ops the template reads negated (an X bracket around it)
};

// What every LoweringContext of one construct() run shares.
struct Shared {
  llvm::Module &M;
  const loops::KOptions &KO;
  llvm::Function *orig = nullptr;      // S.F of the construct() run
  llvm::Function *out = nullptr;       // where the new IR goes
  // cq-ncv3h (rule 17): set by the walker while it dispatches a __cq_invert_begin outside quantum arms: the handles a
  // later instruction still reads (null in a loop unit, whose trips flush after their walk).
  const std::vector<llvm::Value *> *beginLive = nullptr;
  llvm::IRBuilder<> B;
  // Insertion order, never pointer hash order: several walks over it emit (cq-fm68i).
  llvm::MapVector<const llvm::Value *, llvm::SmallVector<Operand, 4>> binds;
  // Rule 26 (cq-zo7ja): a packed integer a phi reads: its whole, minted where its fields are live, and the fields it was minted from.
  llvm::DenseMap<const llvm::Value *, std::pair<llvm::SmallVector<llvm::Value *, 2>, Operand>> packedForPhi;
  // CR §1.4: a variadic clone's block formal (calls::lowerVarargs stores it at llvm.va_start).
  llvm::SmallVector<Operand, 4> varargs;
  llvm::DenseMap<const llvm::BasicBlock *, llvm::BasicBlock *> blocks;
  // cq-dcw0i: the classical guards' branches (rule 8), whose edges pred decodes over every bound classical atom.
  llvm::DenseSet<const llvm::Instruction *> guardBranches;
  std::unique_ptr<Uncompute> unc;
  std::unique_ptr<PathPredicates> preds;
  std::optional<Pred> curPred;
  std::vector<std::vector<llvm::CallInst *>> gateLogs;   // open logs, by token
  std::vector<bool> gateLogOpen;
  // Rule 2: rail handle -> the original measuring call (a cq_measure, or a clone call that measures its actual, cq-ihlt), the
  // classical outcome, and the original value it measures. Whether a read at the instruction lowered sees the outcome is
  // static (measuredHere, cq::measuredBefore, the predicate taint reads by too).
  struct Measurement { const llvm::Instruction *at; llvm::Value *outcome; const llvm::Value *v; };
  llvm::DenseMap<const llvm::Value *, Measurement> measured;
  // The taint of an original value in this run's specialization (spine::isQ), for cq::measuredBefore.
  std::function<bool(const llvm::Value *)> isQ;
  // Rules 2, 14 (owner 2026-11-15, cq-amtcn): a loop-carried value's rail once measured. Inside its loop a direct read of the
  // measured phi that the trip's own cq_measure reaches is that trip's outcome (Collapse.cpp carriedOutcome, taint's
  // measuredRead), in every trip, an exit test included; another value bound to the same rail, and every read after the
  // loop, stays the rail (LoweringContext::operand, Collapse.cpp classify).
  llvm::DenseSet<const llvm::Value *> carriedMeasured;
  // cq-9kcq (CR rules 2, 14): the headers of the original K-loops, each lowered as one rolled trip (loops-cutoff).
  // The rail a trip's carried value gets from the trip before is measured only where a next trip runs (the trip
  // counter, a classical condition), so lowerMeasure measures a kept basis copy of it, as with a classical exit test.
  llvm::DenseSet<const llvm::BasicBlock *> rolledHeaders;
  // cq-ihlt (Collapse.cpp): a rail passed to a rule 18 clone whose callee measures that formal. `call`
  // is the original call; `out` the last instruction the call's lowering emitted (the re-read goes right
  // after it), nullptr when the lowering ended at the start of `endBlock`; `arg` the original actual,
  // `always` whether the callee measures it on every path to a return.
  struct CalleeMeasure {
    const llvm::Instruction *call = nullptr;
    llvm::Instruction *out = nullptr;
    llvm::BasicBlock *endBlock = nullptr;
    const llvm::Value *arg = nullptr;
    bool always = false;
  };
  llvm::DenseMap<const llvm::Value *, CalleeMeasure> calleeMeasured;
  // Rule 2 classical collapse (Collapse.cpp): how each rail the spine's emitters minted got its
  // basis value, and the classical recomputations already emitted.
  llvm::DenseMap<const llvm::Value *, RailHist> hist;
  llvm::DenseMap<const llvm::Value *, llvm::Value *> collapsed;
  // Rule 10 state preparation: the original values lowered as a register's state (a classical-angle
  // cq_theta routed to rot::lowerControlledTheta, a phi routed to rot::lowerStatePrepMerge). A
  // quantum phi with one of them among its incomings is a state-prep merge, never a select (cq-gtcn).
  llvm::DenseSet<const llvm::Value *> statePreps;
  // Dominance over the original function(s): one tree per function read.
  std::map<const llvm::Function *, std::unique_ptr<llvm::DominatorTree>> dts;
  // Loops over the original function(s): one per function read, over dt(F) (so valid exactly where dt(F) is).
  std::map<const llvm::Function *, std::unique_ptr<llvm::LoopInfo>> lis;
  // The original instruction being lowered.
  const llvm::Instruction *cur = nullptr;
  // cq-4xyix (CR rule 5 Tape region): the instructions of `orig` between __cq_tape_begin and __cq_tape_end (tapeAt).
  std::optional<llvm::SmallPtrSet<const llvm::Instruction *, 32>> tapeInsts;
  // cq-99f7: the loop module's trip rail for the lowerInstruction call in progress (nullptr = none),
  // and the conjunction flag minted for it (nullptr until currentFlag() asks under a non-top predicate).
  llvm::Value *tripFlag = nullptr;
  llvm::Value *tripZeroRail = nullptr;   // rule 14: a re-rolled K-loop's a_0, whose pre-header guard is the latch test at trip 0 by SCEV
  // cq-wuzt3 (rules 5, 8, 14; 55): in a rolled K-trip, the chain predicate phi whose trip-0 value is the seed, an arm's
  // false-edge flag (a negated atom; not tripZeroRail), and the trip counter. A kept store under that phi keeps a copy of the trip's
  // predicate; trip 0's copy is closed by rule 8's X bracket (xorc with j == 0), so it holds the guard's atom as the static
  // trip 0 keeps it (bus::keptControl), not its negation.
  llvm::Value *rolledZeroQ = nullptr;
  llvm::Value *rolledZeroJ = nullptr;
  llvm::Value *tripConj = nullptr;
  // The predicate the trip rail implies by its seed (nullptr = none known): lowerInstruction's seedPred.
  const Pred *tripSeedPred = nullptr;
  // cq-s7c4: lowerConditionAsData in progress: a factored branch condition is still computed as data.
  bool conditionAsData = false;
  // cq-s32y: a register's pre-rotation value read after its in-place rotation reads a copy taken
  // just before the Ry (PreRotation.cpp). orig -> (the cq_theta, the rotated rail h, the copy c, the
  // original blocks reachable from the cq_theta's end without redefining orig).
  struct PreRot {
    const llvm::Instruction *T = nullptr;
    llvm::Value *h = nullptr;
    llvm::Value *c = nullptr;
    llvm::DenseSet<const llvm::BasicBlock *> reach;
  };
  llvm::DenseMap<const llvm::Value *, PreRot> preRot;
  // cq-0hhk: a quantum switch's case atoms (rule 13) are its scrutinee's value AT THE SWITCH; pred
  // mints them where a flag or a select reads them. When a cq_theta rotates the scrutinee's rail in
  // place inside the switch's region (PreRotation.cpp), the atoms read a copy taken just before the
  // Ry: scrutinee orig -> that copy. Cleared each time the walker lowers the switch.
  llvm::DenseMap<const llvm::Value *, llvm::Value *> switchSnap;
  // cq-nvfi: every non-diagonal gate (ry, ry_qangle, controlled or not) on a rail, in emission order.
  llvm::DenseMap<const llvm::Value *, llvm::SmallVector<llvm::CallInst *, 2>> rotations;
  // cq-5ajv: for each non-diagonal gate (rotations) and each in-place write (RailHist::writes), the
  // original instruction being lowered when it was emitted.
  llvm::DenseMap<const llvm::CallInst *, llvm::SmallVector<const llvm::Instruction *, 2>> gateAt;
  struct View {
    llvm::Value *rail = nullptr;
    unsigned bits = 0;
    bool cell = false;
  };
  llvm::MapVector<const llvm::Value *, View> views;   // insertion order, as binds
  llvm::DenseSet<const llvm::Value *> narrowSkipped;
  // cq-1lj5r (Opcode.cpp notView): `xor i1 x, true` of a loaded x whose every reader is one template. It is not lowered
  // and has no binding: the reader being dispatched (`dispatching`) gets x's rail from operand() (notPending: the rail
  // and that reader), and its template reads it inside an X bracket (emitTemplate). Any other read is the xor template.
  llvm::DenseSet<const llvm::Value *> notSkipped;
  struct NotRead { llvm::Value *h; const llvm::Instruction *at; bool used; };
  llvm::SmallVector<NotRead, 2> notPending;
  const llvm::Instruction *dispatching = nullptr;   // the instruction or merged phi being lowered (Dispatch, lowerMerge)
  // cq-0umd (Views.cpp): rule 26 packed integers. A value bound field-wise as the fields of an ABI
  // coercion (159: struct { int, int } as one i64) maps here to its field boundaries in bits, low
  // bits first ({0, c1, ..., N}); its binding holds one Operand per field (a handle, or a classical
  // value of the field's width, the constant 0 for a field the packing leaves zero).
  llvm::DenseMap<const llvm::Value *, llvm::SmallVector<unsigned, 4>> packs;
  // A narrowed icmp ne of i1 views, lowered as xor_i1: its two narrow operands (rule 6 reads them).
  llvm::DenseMap<const llvm::Value *, llvm::SmallVector<const llvm::Value *, 2>> narrowXor;
  // CR rule 6: the rails a clean-up was requested for (Opcode.cpp). A template rail reading one of them
  // is no longer garbage rule 5 can uncompute (cq-tmvo).
  llvm::DenseSet<const llvm::Value *> ruleSixCleaned;
  llvm::DenseMap<llvm::Value *, llvm::SmallVector<llvm::Value *, 2>> ruleSixReads;   // a cleaned rail -> the rails its inverse reads
  // The final rail of a loop's rule-6 chain (Classical.cpp planRuleSix): the carried register. A trip's old rail is
  // cleaned in the next trip, so the header phi it feeds is no reader once the loop has exited.
  llvm::DenseSet<const llvm::Value *> carriedFinal;
  // cq-mgkr (CR rule 6, dead on one classical path only, through a composite update): a classical merge M
  // whose arms are bijective updates of a dead y that are garbage read only by M; y is cleaned from the
  // first bijective update of M's value instead (per path, its inverse composed with the arm's).
  struct MergeSix {
    llvm::Value *Y;
    struct Arm { llvm::Value *guard; llvm::Instruction *U; };
    llvm::SmallVector<Arm, 2> arms;
    bool every;
  };
  llvm::DenseMap<const llvm::Value *, MergeSix> mergeSix;
  // cq-mgkr (LoweringContext::addJoinArm): incomings of a unit-bound join phi that the unit could not read
  // (defined in a block lowered after the loop), selected in by the walker at the phi's block.
  std::map<const llvm::PHINode *, std::vector<std::pair<Pred, const llvm::Value *>>> joinArms;
  // cq-i9wk (CR rule 19): results of calls of in-place callees reached with no quantum argument that are
  // FROZEN (a register the callee minted or its rule-6 image): kept here like a register of this function.
  llvm::DenseSet<const llvm::Value *> frozenResults;
  struct PendingSix {
    LoweringContext *ctx;
    llvm::Value *Y;
    llvm::Instruction *I;
    Operand yp;
    llvm::SmallVector<llvm::Value *, 2> blockers;
    // cq-8101: run-time cell loads that may name Y's rail; their reads are noted as Y's uses first.
    llvm::SmallVector<const llvm::Instruction *, 2> loads;
  };
  std::vector<PendingSix> ruleSixPending;
  // cq-hbydr: every plain rule 6 clean-up requested (cleanOrDefer, ruleSixRetry), in request order: a cq_invert end
  // requeues those its region-made rails took down (closeRegionRails).
  std::vector<PendingSix> ruleSixOrigin;
  // cq-su3p (PreRotation.cpp): readers of a register's pre-rotation value that -O1 sank after the
  // cq_theta, lowered just before the rotation. The walker skips them when it reaches them and takes
  // hoistedDefs into the current block's definitions after the dispatch that hoisted them.
  llvm::DenseSet<const llvm::Instruction *> hoisted;
  std::vector<const llvm::Instruction *> hoistedDefs;
  // CR rule 17 (owner 2026-11-26): the cq_invert regions this run opened and has not closed, innermost last. Per region
  // the old values an in-place gate's copy took over (the value, the register's handle it is bound to again at the end)
  // and the copies' rails.
  struct RegionFrame {
    llvm::SmallVector<std::pair<const llvm::Value *, llvm::Value *>, 2> rebound;
    llvm::SmallVector<llvm::Value *, 2> copies;
    // cq-ebdl7 (rules 14, 17): values of a loop in the region read inside the region after the loop and after its end: read
    // in place until the end, then from a kept copy made right before the end (Dispatch).
    llvm::SmallVector<const llvm::Value *, 2> copyAtEnd;
  };
  std::vector<RegionFrame> regions;
  // The original updates lowered as a region's in-place gate, and the quantum phis merging a register with itself:
  // bound to the register's handle, no rule 6 after them.
  llvm::DenseSet<const llvm::Value *> regionGated;
  // CR rule 17 (M2b): the header phis of rolled loops in an open region that a loop module bound to a register's rail for
  // every trip; regionInPlace gates their trip update under the trip's flag.
  llvm::DenseSet<const llvm::Value *> regionLoopPhis;
  // CR rule 17 (cq-ng1no): `icmp ne y, z` (y a view of a register the loop module carries on its rail, z in {0, 1}) whose
  // zext is the register's next value: the in-place gate copy_i1(z, R) (Views.cpp lowerNarrow); its zext binds nothing.
  llvm::DenseSet<const llvm::Value *> regionBoolXor;
  // §1.4: a table clone's K formal.
  llvm::Value *tableK = nullptr;
  // Rule 19: the controlled copies a _ctl clone measured: each is the value (a rail), never uncomputed.
  llvm::DenseSet<llvm::Value *> ctlMeasured;

  Shared(llvm::Module &M, const loops::KOptions &KO) : M(M), KO(KO), B(M.getContext()) {}
  llvm::DominatorTree &dt(const llvm::Function &F);
  llvm::LoopInfo &li(const llvm::Function &F);
  // Does the original instruction `def` dominate the instruction being lowered?
  bool dominatesCurrent(const llvm::Instruction *def);
};

Shared &shared(LoweringContext &);
// cq-4xyix (CR rule 5 Tape region): is the original instruction I (default: the one being lowered) inside a tape region:
// every instruction of a `_keep` clone, and one between the markers in the IR the compiler receives.
bool tapeAt(LoweringContext &, const llvm::Instruction *I = nullptr);
// A tape id quantum in this clone (a formal of a table clone, CR §1.4): the function's markers open no tape region there
// and its code is lowered as outside one (rule 5 sentences 1 to 3; SPEC_ISSUES.md). Taint decides the same (inTapeRegion).
bool quantumTapeId(LoweringContext &);
// The shared dt(F) / li(F) while F is the frozen original of the construct() run (cq::frozenEpoch), else ones of the
// caller's own built in `own` / `ownLI` (a function that may be edited, or outside the walk).
inline llvm::DominatorTree &dtOrOwn(Shared &sh, const llvm::Function &F, std::optional<llvm::DominatorTree> &own) {
  return frozenEpoch(F) ? sh.dt(F) : own.emplace(const_cast<llvm::Function &>(F));
}
inline llvm::LoopInfo &liOrOwn(Shared &sh, const llvm::Function &F, std::optional<llvm::DominatorTree> &own,
                               std::optional<llvm::LoopInfo> &ownLI) {
  return frozenEpoch(F) ? sh.li(F) : ownLI.emplace(own.emplace(const_cast<llvm::Function &>(F)));
}
// cq-8un4 (Context.cpp): the walker brackets each loop unit's loops:: call; LoweringContext::loopUnit()
// reads the innermost one running.
void pushLoopUnit(LoweringContext &, const llvm::Loop &);
void popLoopUnit(LoweringContext &, const llvm::Loop &);
// CR rule 6 after an original instruction is lowered, or a quantum-join phi merged (Opcode.cpp).
void ruleSixAfter(LoweringContext &, llvm::Instruction &);
// cq-2ql9: rule 6 clean-ups ruleSixAfter deferred until the garbage rails reading the old value settle;
// called after every ruleSixAfter (Opcode.cpp).
void ruleSixRetry(LoweringContext &);
// CR rule 17 (owner 2026-11-26, Opcode.cpp): inside an open cq_invert region (outside loops), an add, xor or sub that
// updates a register of the region in place is one core gate on the register's rail, bound to it; returns false when I
// is no such update (it is then lowered as anywhere else).
bool regionInPlace(LoweringContext &, llvm::BinaryOperator &I);
// The register's handle when every incoming value of the quantum phi is bound to that one register of an open region
// (an update in a quantum arm merged with the old value), else nullptr.
llvm::Value *regionMerge(LoweringContext &, llvm::PHINode &);
struct InverseStep { abi::TemplateSpec spec; llvm::SmallVector<Operand, 3> ops; };
std::optional<InverseStep> inverseStep(llvm::Instruction &U, llvm::Value *Y, Operand yp,
                                       llvm::function_ref<Operand(llvm::Value *)> operandOf,
                                       llvm::function_ref<bool(llvm::Value *)> readsY);

// Rule 2 classical collapse (Collapse.cpp, contract at its top). noteTemplate/noteCore keep the
// histories (called by emitTemplate/emitCore); collapse returns the classical value a rail holds at
// the builder's point when it depends only on measured rails and classical values, else nullptr.
void noteTemplate(Shared &, llvm::CallInst *fwd, const abi::TemplateSpec &, llvm::ArrayRef<Operand>,
                  const llvm::Value *orig);
void noteCore(Shared &, llvm::CallInst *call, const abi::CoreSpec &, llvm::ArrayRef<llvm::Value *>);
// Rule 2, collapse is static (cq-8nj3o): is the rail measured on every path reaching the instruction being lowered (sh.cur)?
bool measuredHere(Shared &, llvm::Value *handle);
// Rule 2's re-measurement: a measurement of the rail was emitted before the builder's point (decides a cq_measure's read only).
bool measuredEarlier(Shared &, llvm::Value *handle);
// Its classical outcome there, else nullptr. With
// `reread` (a cq_measure's read, rule 2's classical re-read) also when a measurement of it was emitted before the point.
llvm::Value *outcomeAt(LoweringContext &, llvm::Value *handle, bool reread);
llvm::Value *collapse(LoweringContext &, llvm::Value *handle);
// cq-i962: the classical value a rail holds at the builder's point when it is a function of measured
// rails and classical values only, a rail built from classical seeds alone included (a value computed
// after a collapse, 'only from measured rails and classical values', rule 2); else nullptr. Used for
// cq_measure only (CR rule 2: a cq_measure of a value rule 2 made classical is a classical read):
// elsewhere a seeds-only rail stays the quantum control flow's representation.
llvm::Value *classicalRead(LoweringContext &, llvm::Value *handle);
// cq-ihlt (decision A on rule 2): after calls::lowerLifted emitted a clone call, note every rail
// passed to it whose formal the callee measures. calleeCollapse(h, at): when the rail h is classical
// only because a callee measured its quantum sources, emit for each such source a cqrt_measure on its
// rail right after the clone call (a classical re-read of the measured rail, CR rule 2), mark it
// measured, and return h's classical recomputation; nullptr when that does not make h classical.
// `start`/`before`: the output block and the instruction before the builder's point when the call's
// lowering began (nullptr: the block's start).
void noteCalleeMeasures(LoweringContext &, const llvm::CallBase &orig, llvm::BasicBlock *start,
                        llvm::Instruction *before);
llvm::Value *calleeCollapse(LoweringContext &, llvm::Value *handle, const llvm::Instruction &at);
// CR rule 2 (2026-11-02, cq-29ej: collapse is static): every path of the source function from the
// definition of v to a return passes a cq_measure of v (or `also`, a measuring call); quantum branches
// are no choice (their arms all run).
bool measuredOnEveryPath(LoweringContext &, const llvm::Value *v, const llvm::Instruction *also = nullptr);
// The same answer in the specialization S, the one a caller of S reads (calls: does a clone measure its formal itself?).
bool measuredOnEveryPath(const TaintInfo &, const Specialization &S, const llvm::Value *v, const llvm::Instruction *also = nullptr);

// cq-s32y (PreRotation.cpp). Before a cq_theta on an existing rail h is lowered: when a use of its
// operand v (or of another value bound to h) is not before the rotation, h is copied into a fresh
// rail c (alloc 0, copy_<W>), returned for finishPreRotation, which rebinds v to c after the
// lowering emitted the Ry on h. A use is before the rotation when it is lowered already, or (a phi's
// incoming) its edge is not reachable from the cq_theta without passing v's definition.
// cq-xu07: when v is a load whose cell (or another holder of the cell's rail) may be read after the
// rotation, the Ry hits the copy instead (rotCopy): v is bound to c while the cq_theta is lowered and
// back to h after it, so the cell, v and every other holder keep the unrotated rail.
// cq-6qum: likewise (rotCopy) when the cq_theta is uncontrolled (rule 2, or rule 15: cq-r9j0), v is a
// rule 10 register state (Shared::statePreps) and v is read after the rotation: the register keeps h.
struct PendingCopy {
  const llvm::Value *v = nullptr;   // the operand, when it is read after the rotation (else nullptr)
  Shared::PreRot rec;
  bool rotCopy = false;
  // Views of h (cq-su3p) and other values bound to h read after the rotation: they read rec.c after it.
  llvm::SmallVector<const llvm::Value *, 2> views;
  llvm::SmallVector<std::pair<const llvm::Value *, Shared::PreRot>, 2> aliases;
};
std::optional<PendingCopy> beginPreRotation(LoweringContext &, llvm::CallInst &theta, bool uncontrolled);
void finishPreRotation(LoweringContext &, std::optional<PendingCopy> &);
// The operand a phi being lowered (Shared::cur) reads for orig: a value copied before a rotation is
// the rotated rail itself on edges that are not after the rotation (the register a merge names).
Operand atPhiEdge(Shared &, const llvm::Value *orig, Operand bound);

// cq-su3p, rule 3 representation views (Views.cpp, contract at its top). viewMerge lowers a
// quantum phi that merges zexts of one register's states (rule 10 seen through a representation
// change) and returns true, or returns false when the phi is not one. lowerNarrow lowers a zext,
// trunc or icmp eq/ne that narrows (returns false otherwise). narrowUsers: does every use of v
// narrow (v of iN viewed at bits M)? narrowValue: the original narrow value behind v (its zext
// source, v itself for a view phi or a constant), or nullptr.
bool viewMerge(LoweringContext &, llvm::PHINode &);
bool lowerNarrow(LoweringContext &, llvm::Instruction &);
// cq-1lj5r: is I an `xor i1 x, true` that is not lowered (Shared::notSkipped)? Records it when so.
bool notView(LoweringContext &, llvm::BinaryOperator &I);
// cq-1lj5r: runs lower with U as Shared::dispatching; every negated rail operand() handed U must have been read by a
// template of U (internal error otherwise).
void lowerReader(Shared &, const llvm::Instruction &U, llvm::function_ref<void()> lower);
const llvm::Value *narrowValue(Shared &, const llvm::Value *v, unsigned &bits);
bool narrowUse(LoweringContext &, const llvm::Use &, unsigned bits);
// The uses that read v once skipped zexts are seen through (their users' uses instead).
void readingUses(Shared &, const llvm::Value *v, llvm::SmallVectorImpl<const llvm::Use *> &out);

// cq-0umd, rule 26 packed integers (Views.cpp, contract at its top). lowerPack lowers a quantum
// zext, shl or or-disjoint that packs fields, or a trunc or lshr of a packed value, and returns true;
// false when I is none of these. lowerNarrow calls it first. bindPacked binds orig (an iN) to the
// fields of `cuts` (bit boundaries {0, ..., N}, one Operand per field): field-wise when a field is a
// handle, else as one classical iN rebuilt from the fields (zext, shl, or) at the builder. packFields
// returns the fields of a packed value at the boundaries `cuts`, splitting zero and classical fields
// where needed (a handle field is never split: unimplemented); the value must be packed or classical.
bool lowerPack(LoweringContext &, llvm::Instruction &);
void bindPacked(LoweringContext &, const llvm::Value *orig, llvm::ArrayRef<unsigned> cuts,
                llvm::ArrayRef<Operand> fields);
Operand packedWhole(LoweringContext &, const llvm::Value *);
// The whole iN of fields at the boundaries `cuts` (cuts.back() = N), as packedWhole joins a packed value.
Operand joinPacked(LoweringContext &, llvm::ArrayRef<unsigned> cuts, llvm::ArrayRef<Operand> fields,
                   const llvm::Value *at);
void mintPackedForPhi(LoweringContext &, const llvm::Instruction &);
llvm::SmallVector<Operand, 4> packFields(LoweringContext &, const llvm::Value *v, llvm::ArrayRef<unsigned> cuts);
// The field boundaries of a packed integer as its readers unpack it (a trunc to C bits, an lshr by C,
// a trunc of that lshr: 159's callee formal and caller result), {0, ..., N}; {0, N} when they cut
// nothing. Taint's mask for an integer formal splits it the same way.
llvm::SmallVector<unsigned, 4> unpackCuts(const llvm::Value *v);
// The field boundaries of a packed integer as its writer packs it (taint's resultQuantum reading of a
// returned coercion: or disjoint (shl (zext X), C), (zext Y)), {0, C, N}; {0, N} when it is no packing.
llvm::SmallVector<unsigned, 4> packedCuts(const llvm::Value *v);
// cq-0umd (166, rule 26): per scalar leaf of F's aggregate result type (depth first, as aggr flattens
// it), the field boundaries of that leaf as F's returns pack it (packedCuts of the integer each return's
// insertvalue chain puts there; {0, W} for an integer leaf no return packs, {} for a non-integer leaf).
// Empty when F's result is not an aggregate. Returns that pack a leaf differently: the union of their
// boundaries (CR rule 26, one rail per field of every packing; cq-jkq8).
llvm::SmallVector<llvm::SmallVector<unsigned, 4>, 4> resultLeafCuts(const llvm::Function &F);
// The union of the returns' packedCuts of F's integer result (cq-jkq8); the union of two boundary lists.
llvm::SmallVector<unsigned, 4> resultIntCuts(const llvm::Function &F);
llvm::SmallVector<unsigned, 4> unionCuts(llvm::ArrayRef<unsigned> a, llvm::ArrayRef<unsigned> b);
// The first flattened scalar leaf of the index path idx into t.
unsigned resultLeafIndex(llvm::Type *t, llvm::ArrayRef<unsigned> idx);
// rv's integer leaf value v (or one whole operand of width W) at the boundaries cuts (Views.cpp reshape).
llvm::SmallVector<Operand, 4> packFieldsOf(LoweringContext &, Operand whole, unsigned W,
                                           llvm::ArrayRef<unsigned> cuts, const llvm::Value *at);
// The result's fields in that order: each leaf's type, a packed integer leaf split into its fields.
llvm::SmallVector<llvm::Type *, 4> resultFieldTypes(const llvm::Function &F);

// Binds orig to an operand with an explicit kind (classical collapse binds a quantum orig classically).
void bindOperand(LoweringContext &, const llvm::Value *orig, Operand op);

// The instruction dispatcher of the general construction (Dispatch.cpp). Terminators and phis of the
// walked function are the walker's; dispatch handles every other instruction.
void dispatch(LoweringContext &, llvm::Instruction &);

// cq-i9wk (CR rule 19, Construct.cpp): is the rail h, returned by an in-place lowering, FROZEN: a register
// this function minted (a rail a non-diagonal gate hit), a frozen result of a call it made, or the rule-6
// image of such a rail (a template result whose dead operand rule 6 cleaned against it)?
bool frozenRail(Shared &, llvm::Value *h);
// A template result whose dead operand rule 6 cleaned against it.
bool ruleSixImage(Shared &, llvm::Value *h);
// The record of an in-place lowering's quantum returns, read by its in-module callers (calls::lowerLifted):
// nullptr until F's in-place specialization was constructed (the plugin constructs a callee first unless
// the calls form a cycle); frozen when every quantum value F returns is a frozen rail; registers: how many
// registers it minted are still allocated at its return (liveRegisters), the extra results of its kept
// clone (rule 19).
struct EntryReturn {
  bool frozen = true;
  unsigned registers = 0;                 // mints.size()
  // CR rule 19 (f684858): the union over the return paths of the registers still allocated there, by
  // mint site (the original value the register's rail is bound to), in the original function's order.
  llvm::SmallVector<const llvm::Value *, 4> mints;
  llvm::Type *ret = nullptr;              // the lowered entry's return type (rule 19, 193; rule 26 leaves)
  llvm::SmallVector<bool, 4> leafQ;       // an aggregate return: which leaves are handles
};
const EntryReturn *entryReturn(const llvm::Function &F);
// cq-i9wk (CR rule 19): the registers this function minted (rails a non-diagonal gate hit, frozen results of
// its rule-19 calls) still allocated at a return being lowered (kept, and no rule-6 clean-up registered),
// in the output function's instruction order.
llvm::SmallVector<llvm::Value *, 4> liveRegisters(LoweringContext &);
const llvm::Value *registerMintSite(LoweringContext &, llvm::Value *rail);

// Classical copy of an original instruction into the new IR, operands remapped (Dispatch.cpp).
llvm::Instruction *copyClassical(LoweringContext &, llvm::Instruction &);


// Is v (an original value) quantum in this context's specialization?
bool isQ(LoweringContext &, const llvm::Value *v);
// CR rule 13: v read as the i64 `want` when v is a classical code address of the new IR, else v.
llvm::Value *codeAddressAsInt(llvm::IRBuilder<> &B, llvm::Value *v, llvm::Type *want);
// Rule 20 (192): the allocas whose lifetime the stackrestore `restore` ends: those its llvm.stacksave
// dominates and that reach it, outside every nested scope (a dominated stacksave with a restore of its own).
void scopeAllocas(const llvm::CallBase &restore, llvm::SmallVectorImpl<const llvm::AllocaInst *> &out);
bool anyQuantumOperand(LoweringContext &, const llvm::Instruction &);

} // namespace cq::spine

