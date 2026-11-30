#include "CQ.h"
#include <math.h>
#include <stdbool.h>
/* cq-54tjb (CR rules 5, 14; 176): the same trip-local value(x) sub-loop as triplocal.c, but with a constant trip count:
   -O1 enters its header by falling through (no guard branch). Its reverse still runs in the parent's trip, after the
   oracle's phase and before the next Ry on the cells it read; deferred to the parent's reverse loop it left the
   loop's temporaries entangled with x (A4, kept). Repro of Algorithms backends/sparse/tests/bug_loop_cleanup.c. */
static void rotate(bool *x, double a) { for (int i = 0; i < 2; i++) cq_theta(&x[i], a); }
static unsigned value(const bool *x) { unsigned v = 0; for (int i = 0; i < 2; i++) v |= (unsigned)x[i] << i; return v; }
int lc_oracle(void) {
  bool x[2] = {0};
  rotate(x, M_PI / 2);
  for (int r = 0; r < 2; r++) {
    if (value(x) == 1) cq_phi(M_PI);
    rotate(x, -M_PI / 2);
  }
  return 0;
}
