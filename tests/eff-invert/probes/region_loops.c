/* cq-lonzp (CR rule 17 Registers, rolled loops): several classically bounded loops in one cq_invert region updating one
 * register. Each loop's final value is the register's rail, so the next loop of the region updates it in place too (was:
 * the second loop out of place, its reverse after the end, §6 FAIL). rls_two: two loops; rls_three: three, the first
 * loop's image reaching the end only through the later loops. rls_phase (cq-lrn88): the knapsack iteration's shape, a
 * phase reading the register before the region (its first loop's initial value read where the loop does not reach) and
 * the second loop's rotation under the register's sign bit (was: both loops out of place, x and rem wrong). */
#include "CQ.h"
#include <stdbool.h>
#define N 4
static const unsigned char WT[N] = {5u, 6u, 7u, 9u};
static const unsigned char PR[N] = {3u, 2u, 4u, 1u};
#define PLAIN for (int i = 0; i < 2; i++) { cq_theta(&x[i], 1.0); rem -= x[i] ? WT[i] : 0; }
#define TESTED for (int i = 2; i < N; i++) { cq_theta(&x[i], 1.0); rem += x[i] ? 0 : WT[i]; }
#define SIGNED for (int i = 2; i < N; i++) { \
    rem -= one ? WT[i] : 0; if ((signed char)rem >= 0) cq_theta(&x[i], 1.0); rem += x[i] ? 0 : WT[i]; }
#define THIRD for (int i = 0; i < N; i++) { rem ^= x[i] ? PR[i] : 1; }
int rls_two(void) {
  bool x[N] = {0};
  unsigned char rem = 0;
  cq_theta(&rem, 0.0);
  PLAIN TESTED
  cq_invert_begin(); PLAIN TESTED cq_invert_end();
  int ones = 0;
  for (int i = 0; i < N; i++) ones += cq_measure(x[i]);
  return ones + cq_measure(rem);
}
int rls_three(void) {
  bool x[N] = {0};
  unsigned char rem = 0;
  cq_theta(&rem, 0.0);
  PLAIN TESTED THIRD
  cq_invert_begin(); PLAIN TESTED THIRD cq_invert_end();
  int ones = 0;
  for (int i = 0; i < N; i++) ones += cq_measure(x[i]);
  return ones + cq_measure(rem);
}
int rls_phase(void) {
  bool x[N] = {0};
  bool one = 0; cq_theta(&one, 0.0); one = !one;
  unsigned char rem = 0;
  cq_theta(&rem, 0.0);
  rem ^= 77;
  PLAIN SIGNED
  if (rem > 94) cq_phi(3.14159);
  cq_invert_begin(); PLAIN SIGNED cq_invert_end();
  int ones = 0;
  for (int i = 0; i < N; i++) ones += cq_measure(x[i]);
  return ones + cq_measure(one) + cq_measure(rem);
}
