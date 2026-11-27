/* CR rule 17 (a flush point splits the region) inside a loop of the region (cq-1zt6z): a measurement in each trip
 * flushes the gates recorded before it forward; a rail made in the trip before it and read after it is undone before it
 * and made again after it, so its compute and its uncompute never straddle the flush point. */
#include "CQ.h"
typedef unsigned char u8;
/* Classically bounded loop: s straddles the measurement in every trip. */
int lf_meas(u8 a0, double ta, u8 b0, double tb, int n, u8 k, double p) {
  u8 a = a0, b = b0;
  cq_theta(&a, ta);
  cq_theta(&b, tb);
  cq_invert_begin();
  for (int i = 0; i < n; ++i) {
    u8 s = a * (u8)(i + 3);
    u8 m = cq_measure(b);
    if (s == (u8)(k + m)) cq_phi(p);
  }
  cq_invert_end();
  return cq_measure(a);
}
/* The same with nothing read across the measurement (the phase before it). */
int lf_pre(u8 a0, double ta, u8 b0, double tb, int n, u8 k, double p) {
  u8 a = a0, b = b0;
  cq_theta(&a, ta);
  cq_theta(&b, tb);
  cq_invert_begin();
  for (int i = 0; i < n; ++i) {
    if ((u8)(a * (u8)(i + 3)) == k) cq_phi(p);
    k += cq_measure(b);
  }
  cq_invert_end();
  return cq_measure(a);
}
/* A K-loop (quantum exit) with the straddle in its trip. */
int lf_k(u8 a0, double ta, u8 b0, double tb, u8 x0, double tx, u8 k, double p) {
  u8 a = a0, b = b0, x = x0;
  cq_theta(&a, ta);
  cq_theta(&b, tb);
  cq_theta(&x, tx);
  cq_invert_begin();
  while (x > 0) {
    u8 s = a * (u8)(x + 3);
    u8 m = cq_measure(b);
    if (s == (u8)(k + m)) cq_phi(p);
    x >>= 1;
  }
  cq_invert_end();
  return cq_measure(a);
}
/* Case 3 (a bounded loop with a quantum exit) with the straddle in its trip. */
int lf_c3(u8 a0, double ta, u8 b0, double tb, u8 x0, double tx, int n, u8 k, double p) {
  u8 a = a0, b = b0, x = x0;
  cq_theta(&a, ta);
  cq_theta(&b, tb);
  cq_theta(&x, tx);
  cq_invert_begin();
  for (int i = 0; i < n && x > 0; ++i) {
    u8 s = a * (u8)(x + 3);
    u8 m = cq_measure(b);
    if (s == (u8)(k + m)) cq_phi(p);
    x >>= 1;
  }
  cq_invert_end();
  return cq_measure(a);
}
