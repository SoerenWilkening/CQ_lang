/* cq-8dhs6: rule 5's in-place form at a classical address whose interval holds a change, its load or forwarded value
 * read before the store: `if (x->pick) x->m ^= 5; x->pick ^= (x->m == 5);`. The update of pick is the form behind the
 * test d (Readers), never a kept store on the path d = 1, so inside a cq_invert region nothing of it runs forward or
 * stays as garbage. Was a kept store (a flush point; a rail measured dirty on the state simulator, the walk repro
 * invert_rail_width.c), in ikc_fwd because the forwarded store lay before a quantum arm, in ikc_load because the load
 * had a change before its store. */
#include "CQ.h"
#include <stdbool.h>
typedef struct { unsigned char m; bool left, pick; } node;
__attribute__((noinline)) static void fwd(node *x) {
  cq_theta(&x->pick, 1.0);
  if (x->pick) x->m ^= 5;
  x->pick ^= (x->m == 5);
}
__attribute__((noinline)) static void load(node *x, int size) {
  for (int t = 1; t <= 2; t++)
    if (size == t) cq_theta(&x->pick, 1.0);
  if (x->pick) x->m ^= 5;
  x->left ^= x->pick;
  x->pick ^= (x->m == 5);
}
int ikc_fwd(int s) {
  node x = {0, 0, 0};
  cq_theta(&x.m, 0.0); cq_theta(&x.left, 0.0); cq_theta(&x.pick, 0.0);
  x.m ^= s;
  cq_invert_begin(); fwd(&x); cq_invert_end(); fwd(&x);
  return cq_measure(x.m) | cq_measure(x.left) << 8 | cq_measure(x.pick) << 9;
}
int ikc_load(int s) {
  node x = {0, 0, 0};
  cq_theta(&x.m, 0.0); cq_theta(&x.left, 0.0); cq_theta(&x.pick, 0.0);
  x.m ^= s;
  cq_invert_begin(); load(&x, s); cq_invert_end(); load(&x, s);
  return cq_measure(x.m) | cq_measure(x.left) << 8 | cq_measure(x.pick) << 9;
}
