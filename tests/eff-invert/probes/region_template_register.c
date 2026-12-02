/* cq-1474g (CR rule 17 Registers, ruling in SPEC_ISSUES.md): -O1 reuses an `or` template made before a cq_invert region as
 * the start of the region's idx chain (`xor %28, %43`). The xor of that rule-5 garbage is made out of place in the region
 * and again after the end; the template keeps its _unc (was: the region xored into the template's rail in place and kept
 * it, a leaked i8 rail entangled with x).
 * rlc_lut (cq-xdp8z): the same with a classically bounded loop of cell rotations after the group, as in lut3_8_iter: a
 * cell chain value read after that loop reads the load taken at its first reader (was: no in-place form, the store a
 * flush point inside the region), and that load is uncomputed inside the region and made again after its end (was: kept
 * across the end and un-copied after it).
 * Regenerate region_template_register.O1.ll from the repository root: /usr/local/opt/llvm@19/bin/clang -O1 -S -emit-llvm
 *   -target x86_64-apple-macosx16.0.0 -I spec -include CQ.h tests/eff-invert/probes/region_template_register.c
 *   -o tests/eff-invert/probes/region_template_register.O1.ll */
#include <math.h>
#include <stdbool.h>
#define N 8
typedef unsigned _BitInt(8) reg;
reg cq_theta_reg(reg x, double angle);
reg cq_measure_reg(reg x);
static const reg WT[N] = {5u, 16u, 16u, 19u, 19u, 30u, 20u, 30u};
static const reg PR[N] = {18u, 27u, 20u, 21u, 8u, 12u, 3u, 1u};
static const double TH[N] = {2.0943951023931953, 2.0943951023931953, 2.0943951023931953, 2.0943951023931953, 2.0943951023931953, 1.0471975511965976, 1.0471975511965976, 1.0471975511965976};
#define NG 1
#define K 3
static const reg WS[NG][8] = {{0u, 5u, 16u, 21u, 16u, 21u, 32u, 37u}};
static const reg PS[NG][8] = {{0u, 18u, 27u, 45u, 20u, 38u, 47u, 65u}};
#define PLAIN(BRK) \
    for (int g = 0; g < NG; g++) { cq_theta(&x[K*g+0], TH[K*g+0]); cq_theta(&x[K*g+1], TH[K*g+1]); cq_theta(&x[K*g+2], TH[K*g+2]); \
        idx ^= x[K*g+0] ? (reg)1u : (reg)0; idx ^= x[K*g+1] ? (reg)2u : (reg)0; idx ^= x[K*g+2] ? (reg)4u : (reg)0; \
        rem -= WS[g][idx]; profit += PS[g][idx]; \
        idx ^= x[K*g+0] ? (reg)1u : (reg)0; idx ^= x[K*g+1] ? (reg)2u : (reg)0; idx ^= x[K*g+2] ? (reg)4u : (reg)0; } \
    for (int i = NG*K; i < BRK; i++) { cq_theta(&x[i], TH[i]); \
        rem -= x[i] ? WT[i] : (reg)0; profit += x[i] ? PR[i] : (reg)0; }

int rtr_xor(void) {
    bool x[N] = {0};
    bool one = 0; cq_theta(&one, 0.0); one = !one;
    reg rem = 0, profit = 0, t = 0, idx = 0;
    rem = cq_theta_reg(rem, 0.0); profit = cq_theta_reg(profit, 0.0); t = cq_theta_reg(t, 0.0);
    rem ^= (reg)47u;
    PLAIN(3)
    cq_invert_begin();
    PLAIN(3)
    cq_invert_end();
    int ones = 0;
    for (int i = 0; i < N; i++) ones += cq_measure(x[i]);
    ones += cq_measure(one);
    ones += (int)cq_measure_reg(rem) + (int)cq_measure_reg(profit) + (int)cq_measure_reg(t) + (int)cq_measure_reg(idx);
    return ones;
}

int rlc_lut(void) {
    bool x[N] = {0};
    bool one = 0; cq_theta(&one, 0.0); one = !one;
    reg rem = 0, profit = 0, t = 0, idx = 0;
    rem = cq_theta_reg(rem, 0.0); profit = cq_theta_reg(profit, 0.0); t = cq_theta_reg(t, 0.0);
    rem ^= (reg)47u;
    PLAIN(5)
    cq_invert_begin();
    PLAIN(5)
    cq_invert_end();
    int ones = 0;
    for (int i = 0; i < N; i++) ones += cq_measure(x[i]);
    ones += cq_measure(one);
    ones += (int)cq_measure_reg(rem) + (int)cq_measure_reg(profit) + (int)cq_measure_reg(t) + (int)cq_measure_reg(idx);
    return ones;
}
