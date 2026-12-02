/* cq-yv1ju (CR rule 2 with rule 5): a cq_theta of a value a plain store copied into its cell rotates the value's own rail,
 * not the cell's copy. rct_bool: `cq_theta(&x[0])` before and inside a region on a _Bool array, -O1 forwarding the stored
 * value (was: the region's Ry on cqrt_cell_i1, the cell holding the zext copy, a rotation of no C site). rct_add: the value
 * an in-place add left on the rotated rail, stored, then rotated in the region (a cell chain starting at that store).
 * cq-qtt8g: rct_read, rct_lookup: the region rotates cells -O1 forwarded from the stores before it, and the values read
 * before it are read after its end (the C oracle took the region's store for a flush point: its rotation forward).
 * Regenerate region_cell_theta.O1.ll from the repository root: /usr/local/opt/llvm@19/bin/clang -O1 -S -emit-llvm
 *   -target x86_64-apple-macosx16.0.0 -I spec -include CQ.h tests/eff-invert/probes/region_cell_theta.c
 *   -o tests/eff-invert/probes/region_cell_theta.O1.ll */
#include <stdbool.h>

typedef unsigned _BitInt(8) reg;
reg cq_theta_reg(reg x, double angle);
reg cq_measure_reg(reg x);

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

static const reg RT_WT[4] = {5u, 16u, 19u, 30u};
#define RT_BODY                                                                                                       \
  cq_theta(&x[0], 2.0);                                                                                               \
  rem -= x[0] ? (reg)7u : (reg)0;                                                                                     \
  for (int i = 1; i < 2; i++) { cq_theta(&x[i], 1.0); rem -= x[i] ? RT_WT[i] : (reg)0; }

int rct_read(void) {
  bool x[4] = {0};
  reg rem = 0;
  rem = cq_theta_reg(rem, 0.0);
  RT_BODY
  cq_invert_begin();
  RT_BODY
  cq_invert_end();
  int ones = 0;
  for (int i = 0; i < 4; i++) ones += cq_measure(x[i]) << i;
  return ones + ((int)cq_measure_reg(rem) << 4);
}

static const reg RL_WS[8] = {0u, 5u, 16u, 21u, 16u, 21u, 32u, 37u};
#define RL_BODY                                                                                                       \
  cq_theta(&x[0], 1.0); cq_theta(&x[1], 1.0); cq_theta(&x[2], 1.0);                                                   \
  idx ^= x[0] ? (reg)1u : (reg)0; idx ^= x[1] ? (reg)2u : (reg)0; idx ^= x[2] ? (reg)4u : (reg)0;                     \
  rem -= RL_WS[idx];                                                                                                  \
  idx ^= x[0] ? (reg)1u : (reg)0; idx ^= x[1] ? (reg)2u : (reg)0; idx ^= x[2] ? (reg)4u : (reg)0;

int rct_lookup(void) {
  bool x[8] = {0};
  reg rem = 0, idx = 0;
  rem = cq_theta_reg(rem, 0.0);
  RL_BODY
  cq_invert_begin();
  RL_BODY
  cq_invert_end();
  int ones = 0;
  for (int i = 0; i < 3; i++) ones += cq_measure(x[i]) << i;
  return ones + ((int)cq_measure_reg(rem) << 3) + ((int)cq_measure_reg(idx) << 11);
}
