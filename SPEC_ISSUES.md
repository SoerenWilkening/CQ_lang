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

## CR rule 20, a constant table at a quantum index: the index bound also comes from known bits and the table's extent
- Rule: CR rule 20, *A constant table at a quantum index* (the list of what makes `i` below 2^k)
- Disagreement: the rule lists zext, lshr, or, xor, and-with-mask, select and phi. The pass also takes the bound from LLVM's known bits (a bool load's `!range`, a `shl`), and, when the gep is `inbounds`, every other index is a literal and the index is quantum in every specialization, from the global's extent: k = ceil(log2(last + 1)), last the largest index whose access lies inside the object (an access past the object is outside the domain; an inner index past its row that lands inside the object stays in it). Entries past the object are 0. For k <= 8 the decode is always taken (measured at k = 8: t_ops 266 against the bus load's 516); above 8 bits the bus load stays.
- Evidence: tests/bus-alloc probes/tables.c entries tb_bound, tb_extent, tb_narrow (254 -> 6 `and_i1`), §6-equal to the C program.
- Bead: cq-jms5y
