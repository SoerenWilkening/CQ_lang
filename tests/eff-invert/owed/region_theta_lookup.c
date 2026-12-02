#include <math.h>
#include <stdbool.h>
typedef unsigned _BitInt(8) reg;
reg cq_theta_reg(reg x, double angle);
reg cq_measure_reg(reg x);
static const reg WS[8] = {0u, 5u, 16u, 21u, 16u, 21u, 32u, 37u};
static const reg WT[8] = {5u, 16u, 16u, 19u, 19u, 30u, 20u, 30u};
#define PLAIN \
    cq_theta(&x[0], 1.0); cq_theta(&x[1], 1.0); cq_theta(&x[2], 1.0); \
    idx ^= x[0] ? (reg)1u : (reg)0; idx ^= x[1] ? (reg)2u : (reg)0; idx ^= x[2] ? (reg)4u : (reg)0; \
    rem -= WS[idx]; \
    idx ^= x[0] ? (reg)1u : (reg)0; idx ^= x[1] ? (reg)2u : (reg)0; idx ^= x[2] ? (reg)4u : (reg)0; \
    for (int i = 3; i < BRK; i++) { cq_theta(&x[i], 1.0); rem -= x[i] ? WT[i] : (reg)0; }
int main(void) {
    bool x[8] = {0};
    reg rem = 0, idx = 0;
    rem = cq_theta_reg(rem, 0.0);
    PLAIN
    cq_invert_begin();
    PLAIN
    cq_invert_end();
    int ones = 0;
    for (int i = 0; i < 8; i++) ones += cq_measure(x[i]);
    ones += (int)cq_measure_reg(rem) + (int)cq_measure_reg(idx);
    return ones & 0;
}
