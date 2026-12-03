# Spec issues

Contradictions found in the pinned CQ_spec (see `spec.lock`). CONSTRUCTION_RULES.md wins over an
example; the fix lands in CQ_spec (tracked in its §7 table), never as a workaround here. An entry is
removed when the fix is in CQ_spec and `spec.lock` is re-pinned to it. Version 1 requires this list
to be empty.

Entry format:

```
## <example or CR section>: <one-line summary>
- Rule: <CR rule/section the example or text should follow>
- Disagreement: <what the reference, header or text says vs what the rule requires>
- Evidence: <checker output, input sample, line references>
- Bead: <cq-… id>
```

## Open

## 168_*: the reference folds an offset that follows a quantum index into the address literal
- Rule: CR rule 20, address literals (the offsets after the first quantum index are added on the index side)
- Disagreement: the reference lowering passes `base + 4` as the `_hl` literal of an access `arr[q].field`; the rule gives `add_i64_hl(rail, 4)` and then the literal `base`. 120 and 129 have the same shape.
- Evidence: textual diff of the pass output against the reference for 168 (pass since cq-3v6fh); the §6 verdict is pass on all three.
- Bead: cq-dnip9

## CR rule 20, Data: a value written at a classical address is announced too
- Rule: CR rule 20 (*A value rail written by a bus store or swap at an address rail is announced as data* ... *A classical address needs nothing*); BACKEND_ABI §1.10 *Data*
- Disagreement: a cell's content note is what was last written into it, whatever the address. At a classical address the swapped-out value can itself be noted: cells filled by a copy whose source rail is bounded by an object that holds pointers (Stockfish `do_move`: the `memcpy` of the StateInfo prefix through a quantum `st`). `++st->rule50` at the classical address of `newSt` then swaps back an unknown rail (arithmetic on a noted rail), the cells become unknown, and every later pointer load whose bound covers them gets no note (chess walk: 52 loads over all registered memory). Only the type says the value is not a pointer, at a classical address as at an address rail. The pass announces at both since cq-q4ykp. Proposed CR wording: "A value rail written by a bus store or swap is announced as data, `__cq_data(v)` before the access, at an address rail and at a classical address alike, when the stored value is computed: ... At a classical address a classical value's seed is not announced (it is data by its value). The in-place form (rule 5) announces the rail it swaps back; its cell form has no rail and announces nothing. Rule 22 copies announce nothing (BACKEND_ABI §1.10, Data)." (the sentence "A classical address needs nothing." removed). Proposed BACKEND_ABI §1.10 *Data*: "called on a value rail before the store or swap that writes it, at an address rail or a classical address (`_hl`)", and the case the derivation cannot tell reads "the in-place form (CR rule 5) swaps a value out of cells whose note may include a pointer: an array in the same object as a pointer, or cells filled by a copy from such a bound".
- Evidence: tests/bus-alloc probes/cell.c entries ce_data, ce_pred (announced), ce_add (cell form, not), §6-equal light. Chess `diffuse_n1_k0 -DPRIME -DPART=3`, backend 0249e70: before 52 loads at leaves=972284, 14.97 G gates, 65.2 M qubits, 1.7 GB; after none, 8.05 G gates, 6.90 M qubits, 260 MB (1,912 accesses both). Open: the cell form's update still leaves its cells unknown; announcing the cell handle needs BACKEND_ABI to allow a cell handle in `__cq_data` (the backend at 0249e70 aborts on one, src/rails.c `get`).
- Bead: cq-q4ykp

## CR rule 5 Tape region, §1.4: a tape id that is quantum in a clone
- Rule: CR rule 5 *Tape region* (`id` a classical `int`), §1.4 *Table clones* (every externally visible function has its all-ones table clone, `main` included, BACKEND_ABI §1.14 row)
- Disagreement: the id is classical in the program as written, yet a clone can make it quantum: `main`'s table clone takes `argv` as a rail, so a tape id derived from `argv` is a rail there (and in every clone that clone reaches with it), and so is any id computed from a formal in that function's table clone. The CR gives no construction for `keep_begin` of a rail. The pass decides: in a clone where some `cq_tape_begin` of the function has a quantum id, the function's markers open no tape region and emit nothing, and its code is lowered as outside a region (rule 5 sentences 1 to 3, rule 17 without a tape; calls there reach plain clones, not `_keep` ones). Such a clone is reached only through the clone table or by an indirect call; the clones the program calls by name keep their regions. Proposed CR wording, rule 5 *Tape region*: "In a clone in which a tape id is quantum (a table clone's formal, §1.4), the function's markers emit nothing and its code is lowered as outside a tape region."
- Evidence: tests/eff-keep probes/gen_result.c entry g_tid (`cq_tape_begin(k + 1)` in an external function): cq-lower failed its structural verifier (`handle-in-classical-op` on `cqrt_keep_begin` in `__cq_q_tid_run_1_t`) before, §6-equal to the C program now. The Algorithms walk's test_walk with `walk_diffuse(&x, argv[1][0] - '0')` lowered the same way (`__cq_q_main_11_t`, `__cq_q_walk_diffuse_01_ctl`); it lowers now and its 252 sparse-simulator runs pass.
- Bead: none yet (agents file no beads)

## CR rule 20, a constant table at a quantum index: the index bound also comes from known bits and the table's extent
- Rule: CR rule 20, *A constant table at a quantum index* (the list of what makes `i` below 2^k)
- Disagreement: the rule lists zext, lshr, or, xor, and-with-mask, select and phi. The pass also takes the bound from LLVM's known bits (a bool load's `!range`, a `shl`), and, when the gep is `inbounds`, every other index is a literal and the index is quantum in every specialization, from the global's extent: k = ceil(log2(last + 1)), last the largest index whose access lies inside the object (an access past the object is outside the domain; an inner index past its row that lands inside the object stays in it). Entries past the object are 0. For k <= 8 the decode is always taken (measured at k = 8: t_ops 266 against the bus load's 516); above 8 bits the bus load stays.
- Evidence: tests/bus-alloc probes/tables.c entries tb_bound, tb_extent, tb_narrow (254 -> 6 `and_i1`), §6-equal to the C program.
- Bead: cq-jms5y

## CR rule 6, A select of an update: `f(y)` also read after the select in its block
- Rule: CR rule 6, *A select of an update* ("in such a loop `f(y)` may also have readers that come before `s`"), rule 17 *Registers* (a reader of the old value after the gate reads a copy)
- Disagreement: the rule names readers of `f(y)` before `s` only. With a reader after `s` (`u = rem - w; if (u >> 7) …; rem = q ? u : rem; if (u & 1) …`) the loop fell to rule 14's merge, which inside a cq_invert region ran the region forward. Ruling taken from the goal: a reader of `f(y)` later in `s`'s block is allowed too; `s` is `f(y) − select(c, 0, o)` as before, the two updates are the gates, and the later reader reads `f(y)` after the second gate, i.e. rule 17's copy taken before that gate and cleaned in the trip by rule 6 from the image (outside a region rule 6 keeps its template form). Proposed CR wording, rule 6: "In such a loop `f(y)` may also have readers that come before `s` (that dominate it) or follow it in its block: …; a reader after `s` reads the old value of the second gate (rule 17: a copy inside a region)." The §6 oracle classifies the select alike (OracleInstr.cpp selArm).
- Evidence: tests/loops-classical probes/r6_inplace.c entry sou_after (was owed/region_select_after.c): before measurement 0 reads the forward image (0xdb for 0x5 on q=1, rem=0xf0, n=2); after §6-equal light.
- Bead: cq-ou3wl
