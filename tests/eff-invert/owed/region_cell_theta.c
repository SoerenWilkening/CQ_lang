#include <stdbool.h>
typedef unsigned _BitInt(8) reg;
reg cq_theta_reg(reg x, double angle);
reg cq_measure_reg(reg x);
static const reg WS[2] = {5u, 16u};
#define STEP cq_theta(&x[0], 2.0943951023931953);
int main(void) {
  bool x[3] = {0};
  reg rem = 0, idx = 0;
  rem = cq_theta_reg(rem, 0.0);
  STEP
  cq_invert_begin();
  STEP
  cq_invert_end();
  int ones = 0;
  for (int i = 0; i < 3; i++) ones += cq_measure(x[i]);
  ones += (int)cq_measure_reg(rem) + (int)cq_measure_reg(idx);
  return ones & 0;
}
