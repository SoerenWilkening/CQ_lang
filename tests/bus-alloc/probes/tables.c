/* cq-xdp8z, cq-810fs (SPEC_ISSUES: rule 20, constant tables): a load of a constant table at a quantum index below 2^k is
   the one-hot decode of the index's k bits (and_i1) and the entries XORed under its lines, no bus access; loads at one
   index in one block share the decode (tb_two); in a classically bounded loop the index register is cleaned per trip and
   nothing of the lookup is pushed (tb_loop); inside a cq_invert region (tb_inv). tb_sel: a select of two tables at a
   classical index is the select of their host loads (no address rail). tb_bound (cq-jms5y): an index of bool loads
   (!range) or'ed under selects is proven below 8, 6 and_i1. tb_narrow (cq-88mxy): x0 | x1 << 1 | x2 << 2 is rule 4's
   templates at i8 (no field cut to i7, i6, i2), 6 and_i1. tb_extent (cq-jms5y): an index with no bound below its type
   is bounded by the table's extent (6 entries: k = 3).
   Regenerate: clang -O1 -S -emit-llvm -target x86_64-apple-macosx16.0.0 -include CQ.h tables.c -o tables.O1.ll
   (LLVM 19.1.7). */
#include <stdbool.h>
static const unsigned char W[8] = {0, 5, 16, 21, 16, 21, 32, 37};
static const unsigned char P[8] = {0, 18, 27, 45, 20, 38, 47, 65};
static const unsigned short WS[3][8] = {{0, 5, 16, 21, 16, 21, 32, 37}, {0, 3, 9, 12, 7, 10, 16, 19}, {0, 1, 2, 3, 4, 5, 6, 7}};
static const unsigned short PS[3][8] = {{0, 18, 27, 45, 20, 38, 47, 65}, {0, 2, 4, 6, 8, 10, 12, 14}, {0, 9, 9, 18, 1, 10, 10, 19}};
static const unsigned char D0[6] = {0, 0, 3, 9, 10, 246};
static const unsigned char D1[6] = {5, 16, 16, 19, 30, 20};

unsigned char tb_one(void) {
  bool x[3] = {0};
  cq_theta(&x[0], 1.0); cq_theta(&x[1], 2.0); cq_theta(&x[2], 1.5);
  unsigned char idx = (unsigned char)(x[0] | x[1] << 1 | x[2] << 2), r = 100;
  r -= W[idx];
  return (unsigned char)(cq_measure(x[0]) + cq_measure(x[1]) + cq_measure(x[2]) + cq_measure(r));
}

unsigned char tb_two(void) {
  bool x[3] = {0};
  cq_theta(&x[0], 1.0); cq_theta(&x[1], 2.0); cq_theta(&x[2], 1.5);
  unsigned char idx = (unsigned char)(x[0] | x[1] << 1 | x[2] << 2), r = 100, p = 0;
  r -= W[idx];
  p += P[idx];
  return (unsigned char)(cq_measure(x[0]) + cq_measure(x[1]) + cq_measure(x[2]) + cq_measure(r) + cq_measure(p));
}

unsigned short tb_loop(void) {
  bool x[9] = {0};
  unsigned short rem = 100, profit = 0, idx = 0;
  for (int g = 0; g < 3; g++) {
    cq_theta(&x[3 * g], 1.0); cq_theta(&x[3 * g + 1], 2.0); cq_theta(&x[3 * g + 2], 1.5);
    idx ^= x[3 * g] ? 1 : 0; idx ^= x[3 * g + 1] ? 2 : 0; idx ^= x[3 * g + 2] ? 4 : 0;
    rem -= WS[g][idx]; profit += PS[g][idx];
    idx ^= x[3 * g] ? 1 : 0; idx ^= x[3 * g + 1] ? 2 : 0;   /* x[3g+2] stays in idx: a carried register below 8 */
  }
  int s = 0;
  for (int i = 0; i < 9; i++) s += cq_measure(x[i]);
  return (unsigned short)(s + cq_measure(rem) + cq_measure(profit) + cq_measure(idx));
}

unsigned char tb_inv(void) {
  bool x[3] = {0};
  unsigned char r = 0, idx = 0;
  cq_theta(&x[0], 2.0943951023931953); cq_theta(&x[1], 2.0943951023931953); cq_theta(&x[2], 1.0);
  cq_invert_begin();
  idx ^= x[0] ? 1 : 0; idx ^= x[1] ? 2 : 0; idx ^= x[2] ? 4 : 0;
  r -= W[idx];
  r += P[idx];
  idx ^= x[0] ? 1 : 0; idx ^= x[1] ? 2 : 0; idx ^= x[2] ? 4 : 0;
  cq_invert_end();
  return (unsigned char)(cq_measure(x[0]) + cq_measure(x[1]) + cq_measure(x[2]) + cq_measure(r) + cq_measure(idx));
}

unsigned char tb_sel(void) {
  bool x[6] = {0};
  unsigned char rem = 200;
  for (int i = 0; i < 6; i++) {
    cq_theta(&x[i], 1.0 + 0.1 * i);
    rem -= x[i] ? D1[i] : D0[i];
  }
  int s = 0;
  for (int i = 0; i < 6; i++) s += cq_measure(x[i]);
  return (unsigned char)(s + cq_measure(rem));
}

static const unsigned char WB[8] = {3, 5, 7, 11, 13, 17, 19, 23};
static const unsigned char WE[6] = {3, 5, 7, 11, 13, 17};

unsigned char tb_bound(void) {
  bool x[3] = {0};
  unsigned char rem = 0;
  for (int i = 0; i < 3; i++) cq_theta(&x[i], 0.3 + 0.1 * i);
  unsigned char idx = 0;
  idx ^= x[0] ? 1 : 0; idx ^= x[1] ? 2 : 0; idx ^= x[2] ? 4 : 0;
  rem -= WB[idx];
  int s = 0;
  for (int i = 0; i < 3; i++) s += cq_measure(x[i]);
  return (unsigned char)(s + cq_measure(rem));
}

unsigned char tb_narrow(void) {
  bool x[3] = {0};
  unsigned char rem = 0;
  for (int i = 0; i < 3; i++) cq_theta(&x[i], 0.3 + 0.1 * i);
  unsigned char idx = (unsigned char)(x[0] | (x[1] << 1) | (x[2] << 2));
  rem -= WB[idx];
  int s = 0;
  for (int i = 0; i < 3; i++) s += cq_measure(x[i]);
  return (unsigned char)(s + cq_measure(rem));
}

unsigned char tb_extent(void) {
  unsigned char i = 0, rem = 0;
  cq_theta(&i, 1.0);   /* WE[i] for an i past 5 is outside the domain */
  rem -= WE[i];
  return (unsigned char)(cq_measure(i) + cq_measure(rem));
}
