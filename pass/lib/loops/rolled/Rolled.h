// Module loops-rolled (cq-9kcq, step S1): the rolled region of CR rule 14, shared by loops-classical (and, from
// step S3 on, loops-cutoff's rolled K-loop). A Region owns the forward output blocks of a rolled loop (and its
// nested loops) as segments, flushes each trip's trip-local rails in their own trip, and emits the reverse loop.
// The walk that fills the segments is the caller's (Classical.cpp's Unit).
//
//  Per-trip uncompute (rule 5, as early as allowed). Before the reverse, each segment is flushed at
//  its terminator (Uncompute::flushBefore) with the region's back edges cut, so a rail made and last
//  read within one segment is undone in its own trip (60: the Toffoli flag of q[j] && q[i]); only a
//  path that re-executes the record could put another segment's gate between them. Rule 5's
//  invariant across trips: if the region has a non-diagonal gate (Ry, quantum-angle Ry) on a rail
//  that is not made by a record of the region, and the reverse loop still undoes anything, a later
//  trip's gate may touch a rail an earlier trip's record read: cq::unimplemented. Likewise (cq-vqid)
//  a non-diagonal gate on a rail that an item undone by the reverse loop reads (a merge read: each
//  arm), on a path after that item's forward record that does not make the rail again (later in
//  the same trip, or a later trip on a rail the trip does not remake): cq::unimplemented.
//
//  Deferred reverse (cq-fx3s, CR rule 14: 153, 178). A quantum value read after the outermost loop
//  whose exit rail is made by a record of the loop (a trip's template, a seed of the entry) is read in
//  place (no copy-out), and the reverse is an Uncompute deferred item (recordDeferred) placed after its
//  readers: the loop's exit block X branches to a fresh continuation, and the item, wherever Uncompute
//  places it, starts with a classical branch on "X was passed" (an SSA value: false at the function's
//  entry, true at X), so a path where the loop did not run (the zero-trip guard's skip edge, 178) skips
//  it; the values from before the region it reads are read through phis that name them where the loop
//  ran (poison elsewhere). A value whose exit rail is not the loop's own (an alias of a carried value, a
//  rail from before the loop) is still copied out first; with no deferred value the reverse runs at X.
//
//  Segments. Every forward output block is a segment with its own Uncompute scope (sequential, never
//  nested). After the outermost loop exits, each other quantum value read after the loop is copied out
//  (alloc + copy, Role::Output) and rebound to the copy; then the reverse runs: one reverse block
//  R(F) per segment F, holding emitMirror(scope of F), whose operands defined in the forward region
//  are replaced by pops; F pushes exactly those values before its terminator (i32 words, a wider
//  value low word first, §1.3), so every classical per-trip value is pushed rather than recomputed.
//  A segment with several predecessors pushes a come-from index first, and R(F) pops it last and
//  goes to the reverse of that predecessor: the reverse replays the forward path backwards (loop
//  headers included: come-from "entry" ends that loop's reverse). The reverse of the entry edge is
//  the block Z, where the seeds allocated in E are released (emitMirror of E's scope); the builder
//  is left at the end of Z, where the loop's exit block continues.
#pragma once

#include <functional>
#include <memory>
#include <utility>
#include <vector>

#include "cq/Lowering.h"
#include "cq/Uncompute.h"

#include "llvm/ADT/DenseMap.h"
#include "llvm/ADT/DenseSet.h"
#include "llvm/IR/BasicBlock.h"
#include "llvm/IR/Function.h"
#include "llvm/IR/IRBuilder.h"
#include "llvm/IR/Instructions.h"
#include "llvm/IR/Module.h"

namespace cq::loops::rolled {

// cq-r8-d (185): the SSA value at the end of `at` of a variable that is `v` at the end of block D and
// `dflt` at the entry (and at the end of `reset`, when given), with phis at the joins over the real predecessors. The construction is still
// filling its own phis' incomings when a deferred reverse is placed, and SSAUpdater reads a block's
// predecessors through its leading phi: an empty one hides them, and the value came out poison (a
// `br i1 poison` guard, a free of poison). Uncompute's carryTo, for the loop's guard and reads.
llvm::Value *carryTo(llvm::BasicBlock *at, llvm::BasicBlock *D, llvm::Value *v, llvm::Value *dflt,
                     const llvm::Twine &name, llvm::BasicBlock *reset = nullptr);

// The push/pop stack (CR §1.3: i32 words, a wider value low word first). Every first-class type a per-trip
// value can have: a scalar (integer of any width, floating point, pointer) is its bits in words; a vector,
// struct or array is its elements in order (popped in reverse).
unsigned scalarBits(llvm::Type *t, const llvm::DataLayout &DL);
void pushValue(llvm::IRBuilder<> &B, llvm::FunctionCallee push, llvm::Value *v, const llvm::DataLayout &DL);
llvm::Value *popValue(llvm::IRBuilder<> &B, llvm::FunctionCallee pop, llvm::Type *t, const llvm::DataLayout &DL);

// Is v read after the loop `top` only by what keeps its rail (rule 5, §6 item 1): a measurement, a return, the value of a store?
bool readersKeep(LoweringContext &ctx, const llvm::Loop &top, const llvm::Value *v);

// cq-n1hy7 (CR rules 5, 6, 14): may the code after the loop `top` clean v's rail by rule 6 (the spine's ruleSixAfter: a
// bijective update of v, or a merge with v as an arm, after which v is dead)? Rule 6 replaces the undoing of v's producer
// by an inverse that reads the update's image, a value made after the loop: right for the last trip's instance of a rail
// a trip makes, wrong for every earlier trip's, which the reverse loop undoes with the same mirror. v is a value of the
// loop (a phi is never cleaned itself, an alias of it may be); its readers after the loop are followed through what may alias it.
// Over-approximates: a yes costs one copy.
bool cleanedAfter(const llvm::Loop &top, const llvm::Value *v);

// cq-oyirf (CR rule 17 "A value made in the region and read after its end"): does some reader after the loop `top` keep v's
// rail itself (through merges and aliases): a measurement on every path, a rotation, a return, a stored value, a call that
// takes it? A rail an outermost loop in an open cq_invert region makes crosses the region's end only where a rule keeps it;
// one only computed from is uncomputed inside the region (no rule-6 register), Classical copiedAtEnd and Cutoff's `six`.
bool keptByReader(LoweringContext &ctx, const llvm::Loop &top, const llvm::Value *v);

// cq-037u2 (CR rule 17 with rule 14): is v, a value of the loop `top`, read after the end of a cq_invert region that a path
// from the loop reaches (by an instruction such a path reaches without entering the loop again, directly or through merges
// and pure instructions, which the spine recomputes after the end)? wireExits' afterEnd for a loop lowered inside an open
// region.
bool readAfterInvertEnd(const llvm::Loop &top, const llvm::Value *v);
// cq-ebdl7 (CR rule 17): is v, a value of the loop `top`, also read inside the open region, before its end (by an instruction
// outside the loop that no end precedes, directly or through merges)?
bool readBeforeInvertEnd(const llvm::Loop &top, const llvm::Value *v);

class Region {
public:
  Region(LoweringContext &ctx, llvm::Function &Out) : ctx(ctx), Mod(ctx.M), Out(Out), U(ctx.unc()) {}
  virtual ~Region() = default;

  llvm::BasicBlock *newBlock() { return llvm::BasicBlock::Create(Mod.getContext(), "", &Out); }

  void closeSeg() {
    if (segOpen)
      ctx.unc().closeScope(segs.back().scope);
    segOpen = false;
  }
  void startSeg(llvm::BasicBlock *bb) {
    closeSeg();
    segIdx[bb] = segs.size();
    segs.push_back({bb, ctx.unc().openScope(), bb});
    segOpen = true;
    cur = bb;
    ctx.B().SetInsertPoint(bb);
  }

  // cq-kk46l (rule 8 in a nested K-loop's trips, exits::lowerNestedCutoff's segHook): a block a classical branch of the
  // nested unit makes is a segment like any block of this walk's classical branches: the open segment first takes the
  // block the builder is in (it ends with the branch, or the jump into the join), then bb starts its own.
  void branchSeg(llvm::BasicBlock *bb) {
    if (llvm::BasicBlock *now = ctx.B().GetInsertBlock(); cur && now != cur) {
      segIdx[now] = segs.size() - 1;
      segs.back().bb = now;
    }
    startSeg(bb);
  }
  std::function<void(llvm::BasicBlock *)> segHook() {
    return [this](llvm::BasicBlock *bb) { branchSeg(bb); };
  }

  // A loop of the region: its output header H, entered from `from` (every other predecessor of H is a back edge).
  void addHead(llvm::BasicBlock *H, llvm::BasicBlock *from) { heads.push_back({H, from}); }

  void flushTrips();
  // The reverse from B's block (unterminated); leaves B at the end of an unterminated block. guarded:
  // B's block may be reached on a path where the loop did not run (cq-fx3s): branch around on that.
  void reverse(llvm::IRBuilder<> &B, llvm::BasicBlock *X, unsigned seedScope, bool guarded);

  // cq-9kcq S3b: the setup a caller other than loops-classical's Unit gives the region (loops-cutoff's rolled K-loop).
  // The block the builder is in becomes the last block of the open segment, which is closed (the latch's segment).
  void endSeg() {
    if (llvm::BasicBlock *now = ctx.B().GetInsertBlock(); cur && now != cur) {
      segIdx[now] = segs.size() - 1;
      segs.back().bb = now;
    }
    closeSeg();
  }
  void setOwnSeedScope(unsigned sc) { ownSeedScope = sc; }
  void addExternalInit(llvm::Value *h) { externalInits.push_back(h); }
  // cq-9kcq S4: a rule-6 old rail whose clean-up follows `at` (lateR6).
  void addLateR6(RailId old, llvm::Instruction *at) { lateR6.push_back({old, at}); }
  void setDiagAt(const llvm::Instruction *at) { diagAt = at; }
  // cq-9kcq S5: an exit edge of the loop into its exit block X from the segment block `from`; ix is X's phi naming the
  // edge taken (ix's incoming value on from's edge is this edge's index, in the order of the calls).
  void addExitEdge(llvm::PHINode *ix, llvm::BasicBlock *from) {
    exitIndex = ix;
    exitSegs.push_back(from);
  }
  bool hasCopyScope() const { return copyScope != ~0u; }

  // cq-9kcq S11 (ROLLED_DESIGN.md §3 step 7): a trip-local classically bounded loop of a rolled K-trip is a sub-unit of the
  // K-loop's region, as loops-classical's trip-local sub-loops are (176): `entry` is the block of the open segment the
  // sub-unit is entered from (it ends that segment), `cont` the sub-unit's forward exit into this region, `blocks` the
  // output blocks the sub-unit made. The parent's flushTrips places its reverse in the trip (Sub::unit->finish).
  // cq-9kcq S11f: inReverse, a sub-unit whose values outlive the trip (carried into a later trip, read after the K-loop, or
  // by a record of the trip the reverse undoes): its reverse runs inside this region's reverse, in the reverse of the
  // segment that its continuation enters (addSubAnchor), once per trip that ran it, in reverse trip order.
  void addSub(std::shared_ptr<Region> sub, llvm::BasicBlock *entry, llvm::BasicBlock *cont,
              llvm::ArrayRef<llvm::BasicBlock *> blocks, bool inReverse = false) {
    if (cur && entry != cur) {
      segIdx[entry] = segs.size() - 1;
      segs.back().bb = entry;
    }
    closeSeg();
    cur = nullptr;
    for (llvm::BasicBlock *b : blocks)
      subBlocks.insert(b);
    subBlocks.insert(sub->subBlocks.begin(), sub->subBlocks.end());
    throughSub[cont] = entry;
    subs.push_back({std::move(sub), unsigned(segs.size() - 1), cont, inReverse});
  }
  // cq-9kcq S11f: the rail an inReverse sub-unit's deferred reverse reads besides its own (a |0> seed minted at the start of
  // the segment its continuation enters, a record of that segment's scope): the segment's mirror in this region's reverse
  // resolves the sub-unit's item before that seed's release, after the segment's records that read its exit rails. The
  // sub-unit's frames lie on the push stack between the entering segment's and this segment's: there, and only there, the
  // reverse finds them on top.
  void addExtraRead(RailId r) { extraReads.push_back(r); }
  const std::vector<RailId> &extraReadsOf() const { return extraReads; }

  // The exit of the outermost loop at its exit block T (the builder there), after the trips (cq-fx3s, cq-h5uj; moved from
  // loops-classical's Unit::lowerLoop). wireExits: every quantum value read after the loop (out, with its rail type
  // outW) is read in place when its exit rail is a record of the loop, else copied out (in the copy scope when
  // scopedOf(v): undone by the reverse first); put rebinds it. finishExits: the reverse at T when nothing is read in
  // place, else an Uncompute deferred item after the readers; returns whether it was deferred (the builder is left
  // where the loop continues). X (default T) is the loop's exit block, whose predecessors are the region's exit edges,
  // when the code after the loop continues in a later block T (cq-9kcq S6: a_K's copy under a classical branch on the
  // run-time K, made between X and the reverse).
  // cq-n1hy7: perTripCopy(v), when given: v's exit rail, if a trip's record (one instance per trip), is copied out even
  // though it is a record of the loop (cleanedAfter: a reader after the loop may consume the last instance in place).
  // cq-037u2: afterEnd(v), when given (an outermost loop inside an open cq_invert region): v is read after the region's
  // end; it is copied out and the copy kept, never read in place nor un-copied by the reverse.
  struct ExitWiring {
    std::vector<unsigned> scs;
    llvm::DenseSet<const llvm::Value *> ownedH;
    std::vector<RailId> exits;
  };
  ExitWiring wireExits(unsigned seedScope, llvm::ArrayRef<std::pair<const llvm::Value *, Operand>> out,
                       llvm::ArrayRef<RailType> outW, llvm::Value *stopCur,
                       const llvm::DenseSet<const llvm::Value *> &keptFinal,
                       llvm::function_ref<bool(const llvm::Value *)> scopedOf,
                       llvm::function_ref<void(const llvm::Value *, Operand)> put,
                       llvm::function_ref<bool(const llvm::Value *)> perTripCopy = nullptr,
                       llvm::function_ref<bool(const llvm::Value *)> afterEnd = nullptr,
                       llvm::function_ref<bool(const llvm::Value *)> beforeEnd = nullptr);
  bool finishExits(llvm::BasicBlock *T, unsigned seedScope, const ExitWiring &w, bool keptInPlace,
                   const llvm::Instruction *latchTerm, std::shared_ptr<Region> self, llvm::BasicBlock *X = nullptr);

protected:
  LoweringContext &ctx;   // only while lowerClassical runs: a deferred reverse (cq-fx3s) uses Mod, Out, U
  llvm::Module &Mod;
  llvm::Function &Out;
  Uncompute &U;
  const llvm::Instruction *diagAt = nullptr;   // the instruction the region's diagnostics name (the loop's header terminator)

  struct Seg {
    llvm::BasicBlock *bb;
    unsigned scope;
    llvm::BasicBlock *head;   // bb unless a body instruction branched inside the trip (rule 5's Readers test)
  };
  std::vector<Seg> segs;
  llvm::DenseMap<const llvm::BasicBlock *, unsigned> segIdx;
  bool segOpen = false;
  llvm::BasicBlock *cur = nullptr;   // the open output block, null after a real branch
  llvm::BasicBlock *E = nullptr;     // the outermost loop's entry block (outside the region)
  std::vector<llvm::Value *> externalInits;   // handles defined outside the region read through header phis
  std::vector<std::pair<llvm::BasicBlock *, llvm::BasicBlock *>> heads;   // every loop's output header H and its entry block

  // Trip-local sub-loops (CR rules 5, 14; 176): a classically bounded sub-loop whose quantum values read
  // after it die within the parent's trip is its own unit, with its own reverse loop placed in the
  // parent's trip after the readers of its exit values (the deferred reverse of cq-fx3s, one per trip).
  // nested: this unit is such a sub-loop; resetAt: the parent's output header (where "the sub-loop ran"
  // is false again). The parent finishes it (flushTrips, the deferred item) inside its own flushTrips,
  // after flushing the segment the sub-loop is entered from.
  bool nested = false;
  llvm::BasicBlock *resetAt = nullptr;
  unsigned copyScope = ~0u;   // cq-h5uj: the copies of exit values a per-trip loop reads in place
  bool reversed = false;
  llvm::BasicBlock *revAt = nullptr;   // where this unit's reverse begins (a trip-local sub-loop: inside the parent's trip)
  std::function<void()> finish;
  unsigned ownSeedScope = ~0u;
  std::vector<unsigned> hostScopes;   // the enclosing units' scopes (Uncompute F2)
  struct Sub {
    std::shared_ptr<Region> unit;
    unsigned entrySeg;
    llvm::BasicBlock *cont;   // the sub-unit's continuation (its forward exit into the parent)
    bool inReverse = false;   // cq-9kcq S11f: its reverse runs in the parent's reverse (addSub)
  };
  std::vector<RailId> extraReads;   // cq-9kcq S11f (addExtraRead)
  std::vector<Sub> subs;
  llvm::DenseMap<const llvm::BasicBlock *, llvm::BasicBlock *> throughSub;   // a sub-unit's continuation -> the parent segment entering it
  llvm::DenseSet<const llvm::BasicBlock *> subBlocks;                  // the blocks of the sub-units' regions
  std::vector<std::pair<llvm::Instruction *, unsigned>> entering;   // per segment, an entering edge (flushTrips)
  // cq-bqbty, cq-d4c4m: a rule-6 old rail and the last instruction its clean-up follows (latchNexts): flushTrips places the
  // clean-up in that instruction's block.
  std::vector<std::pair<RailId, llvm::Instruction *>> lateR6;

  // cq-j5mq: a loop with several classical exit edges into one exit block. T's phi naming the edge taken, and per edge
  // the segment block it leaves from: the reverse starts at that segment.
  llvm::PHINode *exitIndex = nullptr;
  std::vector<llvm::BasicBlock *> exitSegs;
  // cq-v0a5c: per exit edge, the scope of the edge's copies of exit values something undoes after the loop (~0u: none), and
  // their rails. The reverse is deferred after their readers and starts by un-copying the edge's.
  std::vector<unsigned> exitEdgeScope;
  std::vector<RailId> exitEdgeRails;
};

} // namespace cq::loops::rolled
