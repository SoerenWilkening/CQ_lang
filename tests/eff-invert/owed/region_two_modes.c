/* cq-73wo4 (open): two cq_invert regions in the arms of a classical branch. cq-lower fails its verifier:
 * invert-register-freed in @__cq_q_main_v_t and its _ctl twin. */
#include <stdlib.h>
#include <stdbool.h>
int cell[2];
__attribute__((noinline)) void f(bool c) { if (c) cell[0] += 3; }
__attribute__((noinline)) void g(bool c) { if (c) cell[1] ^= 5; }
int main(void) {
  int mode = getenv("CQ_MODE") != 0;
  bool c = 0;
  cq_theta(&c, 1.0);
  if (mode) { f(c); cq_invert_begin(); f(c); cq_invert_end(); }
  else { g(c); cq_invert_begin(); g(c); cq_invert_end(); }
  return cq_measure(cell[0]) + cq_measure(cell[1]) + cq_measure(c);
}
