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
- Bead: cq-810fs
