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

## CR rule 6, select of an update: a classically bounded loop, and an update with earlier readers
- Rule: CR rule 6 *In-place update*, "A select of an update" (owner 2026-11-26) and "In a rolled loop" (rule 14's first case, owner 2026-11-29); owner decision 2026-12-02 (cq-810fs).
- Disagreement: the paragraph applies "outside a loop", needs `o` read by `s` only, and says "A rolled loop's accumulator keeps its merge (rule 14)". The pass now also applies it to a select in a loop that has an exit edge and whose exits (and those of the loops around it, likewise) are classical in every specialization but the table clones, and there also when `f(y)` has readers that come before `s` (dominate it): `s = select c, f(y), y` is then `s = f(y) ∘⁻¹ select(c, 0, o)` (`-` for `add`, `+` for `sub`, `^` for `xor`; the `0` in `f(y)`'s arm's place), so `rem -= w; …reads of rem…; rem += x ? 0 : w`, which clang -O1 folds into `u = rem - w` (read by the sign test) and `rem' = select x, u, rem`, is two in-place gates on the carried rail with no rail per trip. Needed CR text: in the select-of-an-update paragraph, "outside a loop, or in a loop with a classical trip count (rule 14's first case)" in place of "outside a loop", plus the sentence "In such a loop `f(y)` may also be read before `s`: then `s = f(y) - select(c, 0, o)` (`+` for `sub`, `^` for `xor`), and `f(y)` and `s` are the in-place clause's two updates of one chain"; "A rolled loop's accumulator keeps its merge" then holds for the other loops (quantum trip count or exit). Inside a `cq_invert` region (rule 17 Registers, "rule 6's select of such an update") the same select is the register's update, `s` its image and `f(y)` a value made in the region, whatever reads `f(y)` before `s`: the reference of §6 (the C oracle) classifies it so (cq-ou1ff); before, it took `f(y)` as the image and `s` as a merge, and failed every sample where `c` was false ("an update reads a value of its register other than the register's").
- Evidence: an 8-item knapsack preparation (`unsigned _BitInt(15)`, bare `rem -= WT[i]` against the `rem -= one ? WT[i] : 0` workaround) goes from 418 qubits / 477 t_ops to 187 / 335 (workaround 201 / 343); 500 items from 6,533 / 18,733 to 703 / 15,285 (workaround 703 / 15,475). Probe tests/loops-classical ip_bare. In a region: repro bare_sub_8_chk.c passes --cq-check (2449 samples), counts 353 t_ops / 74 qubits against 362 / 74 for the `one` form; tests/chk-oracle InvertRegisterLoops test_select_of_an_update_read_before.

## CR rule 20: a constant-table load at a quantum index is the unary-iteration lookup (owner decision 2026-12-02)
- Rule: CR rule 20 table (a load at an address rail is `qram_load_<W>(m, r)`, un-copied after its last reader) and the
  retired list (§0: no QROM); rule 5 sentence 1.
- Disagreement: the owner asked for a construction the text does not have. The pass now lowers
  `load (getelementptr G, c..., i, c'...)`, G a constant global with a definitive initializer, i the access's only quantum
  index (at an array position), below 2^k (k <= 8) on every path (zext, or, xor, select, lshr, a constant mask and phis),
  the other indices classical, as the one-hot decode of i's k bits and the entries XORed under its lines
  (`lines(0) = {1}; per bit b: hi = l & b, lo = l ^ hi`; value = XOR over v of `select(line_v, G[...v...], 0)`), the same
  value since the lines are one-hot. The decode is 2^k - 2 `and_i1` (T-consuming), the rest CNOTs; its `_unc` is the
  AND's measured uncompute, so the lookup-use-unlookup costs 2^k - 2 T instead of 2(2^k - 1) for `qram_load` + `_unc`.
  Loads in one block at one index share the decode. An entry is a literal where it folds, else a host load (an array of
  at least 2^k entries at that position, so each such load is in bounds). Rule 6's rolled-loop clause: a reader of a
  carried chain's intermediate value that is read only as the other operand of an update of another chain cleaned per
  trip counts as uncomputed in its trip (CR text already says so: "a reader of a value between two of them reads the
  rail and is uncomputed before the next gate"); the pass needed it for the lookup's index.
  cq-jms5y: the bound also comes from LLVM's known bits (a bool load's `!range`, a `shl`), and from the global's extent
  when the gep is `inbounds` and every other index a literal: an index whose access leaves the object is outside the
  domain (CLAUDE.md "Domain"), so k = ceil(log2(last + 1)), last the largest index whose access lies inside the object
  (the object's extent, not the dimension's: an inner index past its row that lands inside the object stays in the
  domain); entries past the object are 0, never read. Where no bound below the index type is proven (k = 8 at an i8
  index into a table of 256 or more), the decode is still taken: measured at k = 8 (256-entry u8 table, quantum u8
  index) the decode costs t_ops 266, qubits 3300 against the bus load's t_ops 516, qubits 2336 (`static` table made
  bus-resident by a store); T is the cost the goal ranks first, and a bus load at a k-bit index addresses at least the
  same 2^k cells, so the decode is the cheaper whenever k <= 8. Above 8 bits the bus load stays.
  CR text needed: in rule 20, a row or clause "a load from a constant global at a quantum index of k significant bits is
  the unary-iteration lookup above, no bus access", and QROM removed from §0's retired list (or this construction named
  as not QROM).
- Evidence: lut3_8_prep (repro handover) t_ops 117 -> 95, qubits 174 -> 164; lut3_500_iter t_ops 35638 -> 29458,
  qubits 4647 -> 2456 (no rail pushed per trip); tests/bus-alloc probes/tables.c (tb_one, tb_two, tb_loop, tb_inv,
  tb_bound, tb_narrow, tb_extent) §6-equal to the C program; 29, 188, 197 §6-equal to their references and C programs.
  cq-jms5y: `idx ^= x[j] ? 1 << j : 0` over 3 bools indexing a u8[8] 254 -> 6 `and_i1`, qubits 121 -> 81.
- Bead: cq-xdp8z

## CR rule 20 Host-resident: a select (or phi) of host-resident constant tables (owner decision 2026-12-02)
- Rule: CR rule 20 Host-resident objects ("a load whose pointer operand is, through getelementptrs with untainted indices
  only, a host-resident object stays the plain LLVM instruction"), rule 9.
- Disagreement: `load (gep (select c, A, B), i...)` (or `load (select c, gep A i..., gep B i...)`) with A, B constant
  globals of one type and classical indices reaches no host-resident object through a quantum select, so the text gives
  `select_i64` of the addresses and a `qram_load` at that rail. The owner extends the clause: the load is
  `select c, (load A[i...]), (load B[i...])`, rule 9's select of two host loads (one type: an index valid for one table
  is valid for the other, so both loads are safe). The pass does this for a select; a phi of such pointers is not built.
  CR text needed: the host-resident clause extended to "or a select or phi of such pointers whose objects have one type".
- Evidence: an 8-item `rem -= x ? D1[i] : D0[i]` (unsigned char) 65 -> 46 t_ops, qubits 85 -> 36, as the hand-written
  `d = D0[i]; d ^= x ? DX[i] : 0` form (46, 38); tests/bus-alloc probes/tables.c tb_sel §6-equal.

## CR rule 4: a one-bit test of a register is not one compare template
- Rule: CR rule 4 (a tainted opcode becomes `cq_template_<op>…` into a fresh rail; in-place gates only for rules 2, 5, 6, 10 and seeds)
- Disagreement: owner decision for cq-810fs (2026-12-02): `icmp slt x, 0`, `icmp sgt x, -1`, `icmp eq/ne (and x, 2^b), 0` and `trunc (lshr x, b) to i1` read bit b of x into a fresh i1 rail by `trunc_<W>_to_i1` (bit 0), `lshr_<W>_hl(x, b)` then `trunc` (W − b ≤ 3), else `and_<W>_hl(x, 2^b)`, `lshr_<W>_hl(·, b)`, `trunc`; the `and` / `lshr` emits nothing of its own (every user a bit test in its block); `sgt -1` and `eq` add `xor_i1_hl(bit, 1)` into a further fresh rail (an in-place `not_i1` on a template's rail would leave the icmp's value no template's result: rule 2's collapse and the checker's known-basis rule misread it). The backend builds an `_hl` compare as a carry chain (16 bits: 66 CX and 132 X for `sgt -1`, 256 CX and 32 Toffoli for `slt 0`); the templates above are one CX per quantum bit. CR needs: rule 4 to allow a bit test as this template sequence (several templates for one opcode), and §1.2 to name the forms.
- Evidence: tests/pred/probes/bit_test.c (§6 pass on f1–f5, g1–g5); counts in the cq-810fs commit message.
- Bead: cq-810fs

## CR rule 17 Registers: an xor of rule-5 garbage in a region is made out of place (ruling)
- Rule: CR rule 17 Registers (a register is "a rail live at its begin ... whatever its role"; a register whose begin value was rule-5 garbage is kept after the region) and §6 item 1 (a kept rail entangled with what the region read changes the state the C program computes)
- Disagreement: -O1 restarts a register's chain at a template value made before the region (`xor %28, %43`, %28 an `or` template, lut3_8_iter's idx). Taken as a register, the template's rail is updated in place, kept, and left holding a function of the region's inputs (a leak by §6 item 1, and garbage entangled with x). Ruling (goal: what the C program computes, at least cost): an `xor` update of a register whose rail is rule-5 garbage (a template value its `_unc` still cleans) is not the in-place gate; it is a value made in the region (uncomputed in it, made again after the end), and the garbage keeps its own `_unc`. xor is its own inverse, so the value after the end is the reference's F⁻¹(s). add/sub of such garbage, and an xor a rolled loop of the region carries (cq-ng1no, ilr_i1: the loop's carried register), stay in place and kept until a program needs more. CR text to land: "...and `y`'s rail is one the function owns, no seed and no rule-5 garbage under an `xor`".
- Evidence: tests/eff-invert/probes/region_template_register.c rtr_xor (was a leaked i8 rail on every sample); lut3_8_iter.c passes --cq-check.
- Bead: cq-1474g

## CR rule 17 with rule 5: a rotated cell value read after the `end` (ruling)
- Rule: CR rule 17 "A value made in the region and read after its `end`" (no copy crosses the `end`; a rotation is never repeated; a register the region rotated is its rail as the replay left it) and rule 5's in-place form and cell chain
- Disagreement: the text does not say what a reader after the `end` gets for a value an in-place form or cell chain in the region leaves in its cell (a `cq_theta` result stored back, `x[1]` in lut3_8_iter's idx): it is no pure instruction, so it cannot be recomputed, and its load copy kept across the `end` is the leak the rule forbids (rem measured off by a table entry). Ruling (goal: what the C program computes): such a value (a cell chain's value, or a form's last step or its zext, with no change between the preceding store and the form) is a plain load of its cell made again after the `end`, the cell as the replay left it, as a rotated register is its rail; the load copy taken in the region is uncomputed inside it. CR text to land: in that paragraph, "a value an in-place form or cell chain leaves in its cell is its cell, loaded again after the `end`".
- Evidence: tests/eff-invert/probes/region_lut_form.c rlf_form (was: rem off by 16 on about half the samples); lut3_8_iter.c passes --cq-check with the unary-iteration lookup.
- Bead: cq-xdp8z

## CR rule 2 with rule 5: a cq_theta of a value a plain store copied into its cell (ruling)
- Rule: CR rule 2 (a rotation of an existing rail is an Ry on that rail) and rule 5 Readers (a form may start at the value a preceding store wrote)
- Disagreement: rule 5 lets an in-place form start at the value a preceding plain store wrote, the cell then standing for that value. A plain store copies a rail into the cell, so a cq_theta step that reads that value rotated the copy, not the value's rail. Ruling: a form or cell chain whose cq_theta step reads, unchanged, the quantum value a plain store (no in-place form) wrote is not taken (a classical value has no rail: the cell is the rail its rotation makes, 129, 164); the rotation is the value's rail's (rule 2) and the store is lowered as written.
- Evidence: tests/eff-invert/probes/region_cell_theta.c rct_bool, rct_add (was: "lowered gate ry(cell) corresponds to no C site").
- Bead: cq-yv1ju
