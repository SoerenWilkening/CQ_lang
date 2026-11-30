/* cq-ff5xx: a carried byte whose start is the zext of a bool register (CR rule 3: the zext is a view, skipped where every
 * reader narrows) and whose header phi the classical loop module carries wide: the start is the zext's wide value. Was
 * "spine: %N has no value in the new IR" at the zext. */
#include "CQ.h"
#include <stdbool.h>
typedef struct { bool h[2]; unsigned char m; bool left, pick; } node;
static void prep(node *x, const unsigned char *list) {
  for (int i = 0; i < 2; i++) {
    if (x->left) cq_theta(&x->pick, 1.0);
    if (x->pick) x->m ^= list[i];
    x->pick ^= (x->m == list[i]);
  }
}
int zs_carried(double tl, double tp) {
  unsigned char list[2];
  for (int i = 0; i < 2; i++) { list[i] = 0; cq_theta(&list[i], 0.0); list[i] ^= 10 + 3 * i; }
  node x = {{0, 0}, 0, 0, 0};
  cq_theta(&x.m, 0.0); cq_theta(&x.left, tl); cq_theta(&x.pick, tp);
  prep(&x, list); prep(&x, list);
  return cq_measure(x.m) | cq_measure(x.pick) << 8 | cq_measure(x.left) << 9;
}
