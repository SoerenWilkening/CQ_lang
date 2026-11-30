#include "CQ.h"
#include <math.h>
#include <stdbool.h>
/* cq-ncv3h (CR rule 17: "the compiler places no uncompute of a rail allocated before the region inside it"): value(x)'s
   loop, read by the phase's predicate before the region, is reversed before cqrt_invert_begin. Placed at the return, its
   reverse lay inside the region and the backend replayed it as a recomputation (the evaluator's invert_unc_outside).
   Repro of Algorithms backends/sparse/tests/bug_invert_cleanup.c. */
static void prepare(bool *x) { for (int i = 0; i < 2; i++) cq_theta(&x[i], M_PI / 2); }
static unsigned value(const bool *x) { unsigned v = 0; for (int i = 0; i < 2; i++) v |= (unsigned)x[i] << i; return v; }
int p_cleanup(void) {
  bool x[2] = {0};
  prepare(x);
  if (value(x) == 1) cq_phi(M_PI);
  cq_invert_begin();
  prepare(x);
  cq_invert_end();
  return 0;
}
