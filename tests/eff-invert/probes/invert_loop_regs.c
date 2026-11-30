/* cq-ng1no (CR rule 17 Registers, rolled loop): the walk repro invert_loop_internal.c with prep inlined, so the struct
 * fields m and pick are SSA registers of the region that a classically bounded loop carries. Each trip updates them in
 * place on their rails: pick's rotation under left (rule 10), m ^= pick ? list[i] : 0 (the select of an update), and
 * pick ^= (m == list[i]) (the bool xor, copy_i1); each trip's temporaries are uncomputed in the trip. Nothing is pushed or
 * copied out for the registers; the copies kept past the end were a leak (§6 item 1).
 * ilr_i1: the region alone (-O1 carries pick as an i1 phi). ilr_view: cq_invert(prep); prep (-O1 carries pick as an i8
 * view of its _Bool rail, the next value a zext of the bool xor). */
#include "CQ.h"
#include <stdbool.h>
#define M 2
typedef struct { bool h[2]; unsigned char m; bool left, pick; } node;
static void prep(node *x, const unsigned char *list) {
  for (int i = 0; i < M; i++) { if (x->left) cq_theta(&x->pick, 1.0); if (x->pick) x->m ^= list[i]; x->pick ^= (x->m == list[i]); }
}
int ilr_i1(int s) {
  unsigned char list[M];
  node x = {{0, 0}, 0, 0, 0};
  for (int i = 0; i < M; i++) { list[i] = 0; cq_theta(&list[i], 0.0); list[i] ^= 10 + 3 * i; }
  cq_theta(&x.m, 0.0); cq_theta(&x.left, 0.0); cq_theta(&x.pick, 0.0);
  x.m ^= s;
  cq_invert_begin(); prep(&x, list); cq_invert_end();
  return cq_measure(x.m) | cq_measure(x.left) << 10 | cq_measure(x.pick) << 11;
}
int ilr_view(int s) {
  unsigned char list[M];
  node x = {{0, 0}, 0, 0, 0};
  for (int i = 0; i < M; i++) { list[i] = 0; cq_theta(&list[i], 0.0); list[i] ^= 10 + 3 * i; }
  cq_theta(&x.m, 0.0); cq_theta(&x.left, 0.0); cq_theta(&x.pick, 0.0);
  x.m ^= s;
  cq_invert_begin(); prep(&x, list); cq_invert_end(); prep(&x, list);
  return cq_measure(x.m) | cq_measure(x.left) << 10 | cq_measure(x.pick) << 11;
}
