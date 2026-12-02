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
- Bead: cq-810fs
