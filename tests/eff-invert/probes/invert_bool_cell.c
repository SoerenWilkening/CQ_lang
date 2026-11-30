/* cq-8dhs6: rule 5's in-place form `*p ^= *q` on _Bool cells (`zext (icmp ne x, y)`, the step xor_i1) whose operand y is a
 * load the lowering reads at i8 for its other readers: the step reads y's low bit (a trunc), never the i8 rail itself
 * (was cqrt_copy_i1 on an i8 rail). cq_invert(prep) then prep, prep a classical loop over a rotation of a struct bool
 * cell, a controlled xor into a byte cell and a reset xor. */
#include "CQ.h"
#include <stdbool.h>
#include <math.h>
#define M 2
typedef struct { bool h[2]; unsigned char m; bool left, pick; } node;
static void prep(node *x, const unsigned char *list, int size) {
  for (int t = 1; t <= M; t++)
    if (size == t) cq_theta(&x->h[1], 1.0);
  x->h[0] ^= x->h[1];
  x->left ^= x->h[1];
  for (int i = 0; i < M; i++) {
    for (int t = i + 1; t <= M; t++)
      if (x->left && size == t) cq_theta(&x->pick, 2 * asin(sqrt(1.0 / (t - i))));
    if (x->pick) x->m ^= list[i];
    x->left ^= x->pick;
    x->pick ^= (x->m == list[i] && i < size);
  }
}
int ibc_width(int s) {
  unsigned char list[M]; int size = 0;
  node x = {{0, 0}, 0, 0, 0};
  for (int i = 0; i < M; i++) { list[i] = 0; cq_theta(&list[i], 0.0); list[i] ^= 10 + 3 * i; }
  cq_theta(&size, 0.0); size ^= s;
  cq_theta(&x.h[0], 0.0); cq_theta(&x.h[1], 0.0); cq_theta(&x.m, 0.0); cq_theta(&x.left, 0.0); cq_theta(&x.pick, 0.0);
  x.h[0] ^= 1;
  cq_invert_begin(); prep(&x, list, size); cq_invert_end(); prep(&x, list, size);
  return cq_measure(x.m) | cq_measure(x.h[0]) << 8 | cq_measure(x.h[1]) << 9 | cq_measure(x.left) << 10 |
         cq_measure(x.pick) << 11;
}
