/* cq-xdp8z (rules 5, 17): the bead's reproducer (a k = 3 lookup generator, one Grover iteration). x's cells are rotated
   in place (rule 5 Same cell), the PLAIN pass is inverted in a cq_invert region, and -O1 merges the idx updates across
   the region's end, so values the region made are made again after it (closeRegionRails): the reader's loadAt bound a
   chain value twice ("spine: %110 bound twice"), and a chain value only a later reader reads stayed unbound. Lowering
   only (the structural verifier): its §6 run is owed (rule 17 with values read after the end).
   Regenerate: clang -O1 -S -emit-llvm -target x86_64-apple-macosx16.0.0 -include CQ.h region_lut3.c -o region_lut3.O1.ll
   (LLVM 19.1.7). */
#include <math.h>
#include <stdbool.h>
#define N 8
#define BRK 5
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
#define PLAIN \
    for (int g = 0; g < NG; g++) { cq_theta(&x[K*g+0], TH[K*g+0]); cq_theta(&x[K*g+1], TH[K*g+1]); cq_theta(&x[K*g+2], TH[K*g+2]); \
        idx ^= x[K*g+0] ? (reg)1u : (reg)0; idx ^= x[K*g+1] ? (reg)2u : (reg)0; idx ^= x[K*g+2] ? (reg)4u : (reg)0; \
        rem -= WS[g][idx]; profit += PS[g][idx]; \
        idx ^= x[K*g+0] ? (reg)1u : (reg)0; idx ^= x[K*g+1] ? (reg)2u : (reg)0; idx ^= x[K*g+2] ? (reg)4u : (reg)0; } \
    for (int i = NG*K; i < BRK; i++) { cq_theta(&x[i], TH[i]); \
        rem -= x[i] ? WT[i] : (reg)0; profit += x[i] ? PR[i] : (reg)0; }
static const reg E[N] = {0u, 0u, 0u, 0u, 0u, 230u, 20u, 30u};
static const reg D0[N] = {0u, 0u, 0u, 0u, 0u, 10u, 246u, 30u};
#define TESTED \
    for (int i = BRK; i < N; i++) { \
        t ^= rem >> 7; if (!(unsigned _BitInt(1))t) cq_theta(&x[i], TH[i]); t ^= rem >> 7; \
        rem += (x[i] ? E[i] : (reg)0) ^ D0[i]; profit += x[i] ? PR[i] : (reg)0; }
#define PREPARE PLAIN TESTED
int main(void) {
    bool x[N] = {0};
    bool one = 0; cq_theta(&one, 0.0); one = !one;
    reg rem = 0, profit = 0, t = 0, idx = 0;
    rem = cq_theta_reg(rem, 0.0); profit = cq_theta_reg(profit, 0.0); t = cq_theta_reg(t, 0.0);
    rem ^= (reg)47u;
    PREPARE
    if (profit > (reg)94u) cq_phi(M_PI);
    cq_invert_begin();
    TESTED
    cq_invert_end();
    cq_invert_begin();
    PLAIN
    cq_invert_end();
    { bool z = 1; for (int i = 0; i < N; i++) z = z && !x[i]; if (z) cq_phi(M_PI); }
    PREPARE
    if (profit > (reg)94u) cq_phi(M_PI);
    int ones = 0;
    for (int i = 0; i < N; i++) ones += cq_measure(x[i]);
    ones += cq_measure(one);
    ones += (int)cq_measure_reg(rem) + (int)cq_measure_reg(profit) + (int)cq_measure_reg(t) + (int)cq_measure_reg(idx);
    return ones & 0;
}
