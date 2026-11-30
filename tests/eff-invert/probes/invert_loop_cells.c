/* cq-ghz2x: cq_invert(prep); prep with prep a classically bounded loop over bus cells (the walk repro
 * invert_rail_width.c, prep's body reduced). In each trip the plain load of pick that a later step reads (left's form,
 * the arm of m) is un-copied in its trip, after its last reader and before pick's next step changes the cell (rule 5
 * sentence 1, Readers). Was pushed and un-copied by the reverse loop after later trips rotated the cell: overtaken,
 * entangled garbage, so the region was no adjoint (the state simulator's result depended on the seed). */
#include "CQ.h"
#include <stdbool.h>
#define M 2
typedef struct { unsigned char m; bool left, pick; } node;
__attribute__((noinline)) static void hfg(node *x, const unsigned char *list, int size) {
  for (int i = 0; i < M; i++) { cq_theta(&x->pick, 1.0); x->left ^= x->pick; x->pick ^= (x->m == list[i] && i < size); }
}
__attribute__((noinline)) static void heg(node *x, const unsigned char *list, int size) {
  for (int i = 0; i < M; i++) { cq_theta(&x->pick, 1.0); if (x->pick) x->m ^= list[i]; x->pick ^= (x->m == list[i] && i < size); }
}
int ilc_hfg(int s) {
  unsigned char list[M] = {10, 13};
  node x = {0, 0, 0};
  int size = 0;
  cq_theta(&size, 0.0); size ^= s;
  cq_theta(&x.m, 0.0); cq_theta(&x.left, 0.0); cq_theta(&x.pick, 0.0);
  x.m ^= s;
  cq_invert_begin(); hfg(&x, list, size); cq_invert_end(); hfg(&x, list, size);
  return cq_measure(x.m) | cq_measure(x.left) << 8 | cq_measure(x.pick) << 9;
}
int ilc_heg(int s) {
  unsigned char list[M] = {10, 13};
  node x = {0, 0, 0};
  int size = 0;
  cq_theta(&size, 0.0); size ^= s;
  cq_theta(&x.m, 0.0); cq_theta(&x.left, 0.0); cq_theta(&x.pick, 0.0);
  x.m ^= s;
  cq_invert_begin(); heg(&x, list, size); cq_invert_end(); heg(&x, list, size);
  return cq_measure(x.m) | cq_measure(x.left) << 8 | cq_measure(x.pick) << 9;
}
