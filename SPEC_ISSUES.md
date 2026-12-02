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

## CR rule 4: a one-bit test of a register is not one compare template
- Rule: CR rule 4 (a tainted opcode becomes `cq_template_<op>…` into a fresh rail; in-place gates only for rules 2, 5, 6, 10 and seeds)
- Disagreement: owner decision for cq-810fs (2026-12-02): `icmp slt x, 0`, `icmp sgt x, -1`, `icmp eq/ne (and x, 2^b), 0` and `trunc (lshr x, b) to i1` read bit b of x into a fresh i1 rail by `trunc_<W>_to_i1` (bit 0), `lshr_<W>_hl(x, b)` then `trunc` (W − b ≤ 3), else `and_<W>_hl(x, 2^b)`, `lshr_<W>_hl(·, b)`, `trunc`; the `and` / `lshr` emits nothing of its own (every user a bit test in its block); `sgt -1` and `eq` add `xor_i1_hl(bit, 1)` into a further fresh rail (an in-place `not_i1` on a template's rail would leave the icmp's value no template's result: rule 2's collapse and the checker's known-basis rule misread it). The backend builds an `_hl` compare as a carry chain (16 bits: 66 CX and 132 X for `sgt -1`, 256 CX and 32 Toffoli for `slt 0`); the templates above are one CX per quantum bit. CR needs: rule 4 to allow a bit test as this template sequence (several templates for one opcode), and §1.2 to name the forms.
- Evidence: tests/pred/probes/bit_test.c (§6 pass on f1–f5, g1–g5); counts in the cq-810fs commit message.
- Bead: cq-810fs
