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
- Disagreement: the paragraph applies "outside a loop", needs `o` read by `s` only, and says "A rolled loop's accumulator keeps its merge (rule 14)". The pass now also applies it to a select in a loop that has an exit edge and whose exits (and those of the loops around it, likewise) are classical in every specialization but the table clones, and there also when `f(y)` has readers that come before `s` (dominate it): `s = select c, f(y), y` is then `s = f(y) ∘⁻¹ select(c, 0, o)` (`-` for `add`, `+` for `sub`, `^` for `xor`; the `0` in `f(y)`'s arm's place), so `rem -= w; …reads of rem…; rem += x ? 0 : w`, which clang -O1 folds into `u = rem - w` (read by the sign test) and `rem' = select x, u, rem`, is two in-place gates on the carried rail with no rail per trip. Needed CR text: in the select-of-an-update paragraph, "outside a loop, or in a loop with a classical trip count (rule 14's first case)" in place of "outside a loop", plus the sentence "In such a loop `f(y)` may also be read before `s`: then `s = f(y) - select(c, 0, o)` (`+` for `sub`, `^` for `xor`), and `f(y)` and `s` are the in-place clause's two updates of one chain"; "A rolled loop's accumulator keeps its merge" then holds for the other loops (quantum trip count or exit).
- Evidence: an 8-item knapsack preparation (`unsigned _BitInt(15)`, bare `rem -= WT[i]` against the `rem -= one ? WT[i] : 0` workaround) goes from 418 qubits / 477 t_ops to 187 / 335 (workaround 201 / 343); 500 items from 6,533 / 18,733 to 703 / 15,285 (workaround 703 / 15,475). Probe tests/loops-classical ip_bare.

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
  CR text needed: in rule 20, a row or clause "a load from a constant global at a quantum index of k significant bits is
  the unary-iteration lookup above, no bus access", and QROM removed from §0's retired list (or this construction named
  as not QROM).
- Evidence: lut3_8_prep (repro handover) t_ops 117 -> 95, qubits 174 -> 164; lut3_500_iter t_ops 35638 -> 29458,
  qubits 4647 -> 2456 (no rail pushed per trip); tests/bus-alloc probes/tables.c (tb_one, tb_two, tb_loop, tb_inv)
  §6-equal to the C program; 29, 188, 197 §6-equal to their references and C programs.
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
