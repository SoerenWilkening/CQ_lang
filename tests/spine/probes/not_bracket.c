/* tests/spine probe (cq-1lj5r, CR rule 8's X bracket on a data read): `z = z && !x[i]` reads each loaded x[i] negated
 * inside not_i1 ... not_i1 around its merge's select and around that select's undo: no xor_i1 rail per item. */
#include <math.h>
#include <stdbool.h>

int reflect(void) {
  bool xs[4] = {0};
  for (int i = 0; i < 4; i++) cq_theta(&xs[i], 1.0);
  bool z = 1;
  for (int i = 0; i < 4; i++) z = z && !xs[i];
  if (z) cq_phi(M_PI);
  int o = 0;
  for (int i = 0; i < 4; i++) o += cq_measure(xs[i]);
  return o;
}
