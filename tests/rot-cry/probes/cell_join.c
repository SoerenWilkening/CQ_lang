#include "CQ.h"
#include <stdbool.h>
/* cq-0gebx (CR rule 5 Same cell): -O1 sinks the arms' stores of a rotated cell into the join (a phi of values through a
   phi of pointers), or LICM carries the cell through a loop and stores it after. Each rotation is a controlled Ry on
   the cell: no load copy, no kept store. */
typedef struct { bool h[3]; bool t[4]; } node;

void join_same(node *x, int size) {
  cq_theta(&size, 0.5);
  if (size == 2) cq_theta(&x->t[1], 1.0);
  if (size == 3) cq_theta(&x->t[1], 0.5);
}

void join_two_cells(node *x, int size) {
  cq_theta(&size, 0.5);
  if (size == 2) cq_theta(&x->t[1], 1.0);
  if (size == 3) cq_theta(&x->t[2], 0.5);
}

void loop_carried(int size, int n) {
  double a[5] = {0.0, 0.3, 0.7, 1.1, 1.5};
  node x = {{0}, {0}};
  for (int i = 0; i < 4; i++) cq_theta(&x.t[i], 0.0);
  cq_theta(&size, 0.5);
  for (int t = 1; t <= n; t++)
    if (size == t) cq_theta(&x.t[1], a[t]);
}
