/* CR rule 17 (owner 2026-11-26, M2a): a register of a cq_invert region updated in a classically bounded loop inside the
 * region is updated in place on its rail every trip (one gate per trip, replayed inverted at the end); the loop stays
 * rolled, nothing is pushed or copied out for the register. */
#include "CQ.h"
typedef unsigned char u8;
u8 W[4] = {5, 9, 16, 19};
/* Grover-style: one item bit per trip (x[i], a bus cell); the trip's compare reads the register before its update and
 * is uncomputed in the trip. */
int rl_grover(u8 r0, double tr, double t, int n) {
  u8 rem = r0;
  bool x[4] = {0, 0, 0, 0};
  cq_theta(&rem, tr);
  cq_invert_begin();
  for (int i = 0; i < n; ++i) {
    if (rem >= W[i]) cq_theta(&x[i], t);
    rem -= x[i] ? W[i] : 0;
  }
  cq_invert_end();
  return cq_measure(rem) + cq_measure(x[0]);
}
/* The same with one carried item bit: its merge is a select over the bit's i8 view, which keeps the trip's compare
 * alive for the reverse loop, a value computed from the register (rule 10 through a rule 3 view in a rolled loop is
 * owed, CR §8): lowered as a value made in the region with a note; FAILS against the full reversal. */
int rl_carried(u8 r0, double tr, double t, int n) {
  u8 rem = r0;
  cq_theta(&rem, tr);
  bool x0 = 0;
  cq_theta(&x0, t);
  cq_invert_begin();
  for (int i = 0; i < n; ++i) {
    if (rem >= W[i]) cq_theta(&x0, t);
    rem -= x0 ? W[i] : 0;
  }
  cq_invert_end();
  return cq_measure(rem) + cq_measure(x0);
}
/* A plain accumulator. */
int rl_acc(u8 a0, double ta, u8 x0, double tx, int n, u8 k, double p) {
  u8 a = a0, x = x0;
  cq_theta(&a, ta);
  cq_theta(&x, tx);
  cq_invert_begin();
  for (int i = 0; i < n; ++i)
    a += x >> i;
  if (a == k) cq_phi(p);
  cq_invert_end();
  return cq_measure(a) + cq_measure(x);
}
/* The previous trip's register value feeds the next trip's operand: the operand is computed from the register's chain,
 * so the update is no in-place form (rule 17): a value made in the region, forward. */
int rl_cross(u8 a0, double ta, u8 x0, double tx, int n, u8 k, double p) {
  u8 a = a0, x = x0, prev = 0;
  cq_theta(&a, ta);
  cq_theta(&x, tx);
  cq_invert_begin();
  for (int i = 0; i < n; ++i) {
    u8 o = (u8)(prev * 3) ^ x;
    prev = a;
    a += o;
  }
  if (a == k) cq_phi(p);
  cq_invert_end();
  return cq_measure(a) + cq_measure(x);
}
/* M2b: a K-loop (quantum exit test) updating a register: y += a_j ? x_j : 0 in place on its rail every trip. */
int rk_acc(u8 a0, double ta, u8 x0, double tx, u8 k, double p) {
  u8 a = a0, x = x0;
  cq_theta(&a, ta);
  cq_theta(&x, tx);
  cq_invert_begin();
  while (x > 0) {
    a += x;
    x >>= 1;
  }
  if (a == k) cq_phi(p);
  cq_invert_end();
  return cq_measure(a);
}
/* M2b, case 3: a classically bounded loop with a quantum exit updating a register: y += a_j ? x_j : 0 every trip. */
int rc3_acc(u8 a0, double ta, u8 x0, double tx, int n, u8 k, double p) {
  u8 a = a0, x = x0;
  cq_theta(&a, ta);
  cq_theta(&x, tx);
  cq_invert_begin();
  for (int i = 0; i < n && x > 0; ++i) {
    a += x;
    x >>= 1;
  }
  if (a == k) cq_phi(p);
  cq_invert_end();
  return cq_measure(a);
}
/* M2b: the Grover-style loop with a quantum item count (a K-loop): the compare reads the register in the trip. */
int rk_grover(u8 r0, double tr, double t, u8 n0, double tn) {
  u8 rem = r0, n = n0;
  bool x[4] = {0, 0, 0, 0};
  cq_theta(&rem, tr);
  cq_theta(&n, tn);
  cq_invert_begin();
  for (u8 i = 0; i < n; ++i) {
    if (rem >= W[i & 3]) cq_theta(&x[i & 3], t);
    rem -= x[i & 3] ? W[i & 3] : 0;
  }
  cq_invert_end();
  return cq_measure(rem) + cq_measure(x[0]);
}
