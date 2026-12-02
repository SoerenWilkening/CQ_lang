/* cq-xdp8z (CR rule 17 with rule 5, lut3_8_iter reduced): a constant table at a quantum index inside a cq_invert region is
 * the unary-iteration lookup (no bus access), so x[1]'s load-theta-store in the region is an in-place form, not a cell
 * chain; its value read after the end (idx) was the form's load copy kept across the end and un-copied after it (rem
 * measured off by a table entry). It is loaded again after the end, as a cell chain value is.
 * Regenerate region_lut_form.O1.ll from the repository root: /usr/local/opt/llvm@19/bin/clang -O1 -S -emit-llvm
 *   -target x86_64-apple-macosx16.0.0 -I spec -include CQ.h tests/eff-invert/probes/region_lut_form.c
 *   -o tests/eff-invert/probes/region_lut_form.O1.ll */
#include <stdbool.h>
typedef unsigned _BitInt(8) reg;
reg cq_theta_reg(reg x, double angle);
reg cq_measure_reg(reg x);
static const reg WT[8] = {5u, 16u, 16u, 19u, 19u, 30u, 20u, 30u};
static const double TH[8] = {2.0943951023931953, 2.0943951023931953, 2.0943951023931953, 2.0943951023931953,
                             2.0943951023931953, 1.0471975511965976, 1.0471975511965976, 1.0471975511965976};
static const reg WS[1][8] = {{0u, 5u, 16u, 21u, 16u, 21u, 32u, 37u}};
#define PLAIN \
    for (int g = 0; g < 1; g++) { cq_theta(&x[0], TH[0]); cq_theta(&x[1], TH[1]); cq_theta(&x[2], TH[2]); \
        idx ^= x[0] ? (reg)1u : (reg)0; idx ^= x[1] ? (reg)2u : (reg)0; idx ^= x[2] ? (reg)4u : (reg)0; \
        rem -= WS[g][idx]; \
        idx ^= x[0] ? (reg)1u : (reg)0; idx ^= x[1] ? (reg)2u : (reg)0; idx ^= x[2] ? (reg)4u : (reg)0; } \
    for (int i = 3; i < 5; i++) { cq_theta(&x[i], TH[i]); rem -= x[i] ? WT[i] : (reg)0; }

int rlf_form(void) {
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
    return ones;
}
