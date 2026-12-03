/* cq-94wsz (CR rule 17 Registers, rule 5): knapsack iterations with one item per loop; -O1 removes both loops and moves the
 * last `rem += x ? 0 : w` after cq_invert_end. The region's store of x[1] is a phi of the cell's controlled rotation and
 * its old value, the pass's in-place form: the C oracle took it for a flush point and ran the region's rem updates
 * forward (rem off by 32). roi_one: one region; roi_two: the two loops in two regions, where the region's store names the
 * cell by a gep -O1 made again after the begin's fence (the oracle compared pointers, not cells).
 * Regenerate region_one_item.O1.ll from the repository root: /usr/local/opt/llvm@19/bin/clang -O1 -S -emit-llvm
 *   -target x86_64-apple-macosx16.0.0 -I spec -include CQ.h tests/eff-invert/probes/region_one_item.c
 *   -o tests/eff-invert/probes/region_one_item.O1.ll */
#include <stdbool.h>
#include <stdint.h>
#define N 2
#define BRK 1
typedef uint8_t reg;
typedef int8_t sreg;
static const reg WT[N] = {5u, 16u};
static const double TH[N] = {2.09, 2.09};
#define PLAIN \
    for (int i = 0; i < BRK; i++) { cq_theta(&x[i], TH[i]); \
        rem -= x[i] ? WT[i] : (reg)0; }
#define TESTED \
    for (int i = BRK; i < N; i++) { \
        rem -= one ? WT[i] : (reg)0; if ((sreg)rem >= 0) cq_theta(&x[i], TH[i]); \
        rem += x[i] ? (reg)0 : WT[i]; }
int roi_one(void) {
    bool x[N] = {0};
    bool one = 0; cq_theta(&one, 0.0); one = !one;
    reg rem = 0;
    cq_theta(&rem, 0.0);
    rem ^= (reg)77u;
    PLAIN TESTED
    
    cq_invert_begin();
    PLAIN TESTED
    cq_invert_end();
    int ones = 0;
    for (int i = 0; i < N; i++) ones += cq_measure(x[i]);
    ones += cq_measure(one);
    ones += (int)cq_measure(rem);
    return ones & 0;
}

int roi_two(void) {
    bool x[N] = {0};
    bool one = 0; cq_theta(&one, 0.0); one = !one;
    reg rem = 0;
    cq_theta(&rem, 0.0);
    rem ^= (reg)77u;
    PLAIN TESTED
    
    cq_invert_begin(); TESTED cq_invert_end();
    cq_invert_begin(); PLAIN cq_invert_end();
    int ones = 0;
    for (int i = 0; i < N; i++) ones += cq_measure(x[i]);
    ones += cq_measure(one);
    ones += (int)cq_measure(rem);
    return ones & 0;
}
