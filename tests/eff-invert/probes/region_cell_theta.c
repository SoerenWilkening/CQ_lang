/* cq-yv1ju (CR rule 2 with rule 5): a cq_theta of a value a plain store copied into its cell rotates the value's own rail,
 * not the cell's copy. rct_bool: `cq_theta(&x[0])` before and inside a region on a _Bool array, -O1 forwarding the stored
 * value (was: the region's Ry on cqrt_cell_i1, the cell holding the zext copy, a rotation of no C site). rct_add: the value
 * an in-place add left on the rotated rail, stored, then rotated in the region (a cell chain starting at that store).
 * Regenerate region_cell_theta.O1.ll from the repository root: /usr/local/opt/llvm@19/bin/clang -O1 -S -emit-llvm
 *   -target x86_64-apple-macosx16.0.0 -I spec -include CQ.h tests/eff-invert/probes/region_cell_theta.c
 *   -o tests/eff-invert/probes/region_cell_theta.O1.ll */
#include <stdbool.h>

int rct_bool(void) {
  bool x[3] = {0};
  cq_theta(&x[0], 2.0943951023931953);
  cq_invert_begin();
  cq_theta(&x[0], 2.0943951023931953);
  cq_invert_end();
  int ones = 0;
  for (int i = 0; i < 3; i++) ones += cq_measure(x[i]) << i;
  return ones;
}

int rct_add(void) {
  unsigned char x[3] = {0};
  cq_theta(&x[0], 1.0);
  x[0] += 3;
  cq_invert_begin();
  cq_theta(&x[0], 0.5);
  cq_invert_end();
  cq_theta(&x[0], 0.25);
  int ones = 0;
  for (int i = 0; i < 3; i++) ones += cq_measure(x[i]) << (8 * i);
  return ones;
}
