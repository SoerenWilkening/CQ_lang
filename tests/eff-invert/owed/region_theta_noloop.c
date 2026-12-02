#include <stdbool.h>
typedef unsigned _BitInt(8) reg;
reg cq_theta_reg(reg x, double angle);
reg cq_measure_reg(reg x);
static const reg WT[4] = {5u, 16u, 19u, 30u};
#ifndef A
#define A 1
#endif
#ifndef B
#define B 3
#endif
#define BODY \
  STEP0 \
  for (int i = A; i < B; i++) { cq_theta(&x[i], 1.0); rem -= x[i] ? WT[i] : (reg)0; }
#ifdef NOSTEP0
#define STEP0
#else
#define STEP0 cq_theta(&x[0], 2.0); rem -= x[0] ? (reg)7u : (reg)0;
#endif
int main(void) {
  bool x[4] = {0};
  reg rem = 0;
  rem = cq_theta_reg(rem, 0.0);
  BODY
  cq_invert_begin();
  BODY
  cq_invert_end();
  int ones = 0;
  for (int i = 0; i < 4; i++) ones += cq_measure(x[i]);
  ones += (int)cq_measure_reg(rem);
  return ones & 0;
}
