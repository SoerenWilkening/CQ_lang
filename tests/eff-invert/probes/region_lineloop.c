/* cq-xdp8z (CR rule 17 Registers): inside a cq_invert region a straight-line update of a register whose image's only later
 * update is a classically bounded loop of the region. The loop carries the register (its header phi entered with the image),
 * so the straight-line update is an in-place gate too (was: lowered out of place, §6 FAIL).
 * Regenerate region_lineloop.O1.ll from the repository root: /usr/local/opt/llvm@19/bin/clang -O1 -S -emit-llvm
 *   -target x86_64-apple-macosx16.0.0 -I spec -include CQ.h tests/eff-invert/probes/region_lineloop.c
 *   -o tests/eff-invert/probes/region_lineloop.O1.ll */
#include <stdbool.h>
#define N 4
static const unsigned char WT[N] = {5u, 6u, 7u, 9u};
#define PLAIN cq_theta(&x[0], 1.0); rem -= x[0] ? WT[0] : 0; \
  for (int i = 1; i < 3; i++) { cq_theta(&x[i], 1.0); rem -= x[i] ? WT[i] : 0; }
int rll_line(void) {
  bool x[N] = {0};
  unsigned char rem = 0;
  cq_theta(&rem, 0.0);
  rem ^= 47u;
  PLAIN
  cq_invert_begin(); PLAIN cq_invert_end();
  int ones = 0;
  for (int i = 0; i < N; i++) ones += cq_measure(x[i]);
  return ones + cq_measure(rem);
}
