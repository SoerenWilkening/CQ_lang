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

## CR rule 17 Registers: an xor of rule-5 garbage in a region is made out of place (ruling)
- Rule: CR rule 17 Registers (a register is "a rail live at its begin ... whatever its role"; a register whose begin value was rule-5 garbage is kept after the region) and §6 item 1 (a kept rail entangled with what the region read changes the state the C program computes)
- Disagreement: -O1 restarts a register's chain at a template value made before the region (`xor %28, %43`, %28 an `or` template, lut3_8_iter's idx). Taken as a register, the template's rail is updated in place, kept, and left holding a function of the region's inputs (a leak by §6 item 1, and garbage entangled with x). Ruling (goal: what the C program computes, at least cost): an `xor` update of a register whose rail is rule-5 garbage (a template value its `_unc` still cleans) is not the in-place gate; it is a value made in the region (uncomputed in it, made again after the end), and the garbage keeps its own `_unc`. xor is its own inverse, so the value after the end is the reference's F⁻¹(s). add/sub of such garbage, and an xor a rolled loop of the region carries (cq-ng1no, ilr_i1: the loop's carried register), stay in place and kept until a program needs more. CR text to land: "...and `y`'s rail is one the function owns, no seed and no rule-5 garbage under an `xor`".
- Evidence: tests/eff-invert/probes/region_template_register.c rtr_xor (was a leaked i8 rail on every sample); lut3_8_iter.c passes --cq-check.
- Bead: cq-1474g

## CR rule 2 with rule 5: a cq_theta of a value a plain store copied into its cell (ruling)
- Rule: CR rule 2 (a rotation of an existing rail is an Ry on that rail) and rule 5 Readers (a form may start at the value a preceding store wrote)
- Disagreement: rule 5 lets an in-place form start at the value a preceding plain store wrote, the cell then standing for that value. A plain store copies a rail into the cell, so a cq_theta step that reads that value rotated the copy, not the value's rail. Ruling: a form or cell chain whose cq_theta step reads, unchanged, the value a plain store (no in-place form) wrote is not taken; the rotation is the value's rail's (rule 2) and the store is lowered as written.
- Evidence: tests/eff-invert/probes/region_cell_theta.c rct_bool, rct_add (was: "lowered gate ry(cell) corresponds to no C site").
- Bead: cq-yv1ju
