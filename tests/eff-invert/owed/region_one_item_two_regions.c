/* cq-94wsz, open: as main() this passes --cq-check since the C oracle follows the phi of a controlled cell rotation;
 * the same body as the function roi_two (tests/eff-invert/probes/region_one_item.c) fails (rem off, a measurement of x
 * off). Not yet reduced. */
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
int main(void) {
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
