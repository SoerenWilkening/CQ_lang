/* tests/chk-kept (CR rule 18, §1.4; rulings Q3, rulings3 E): g measures a rail that is not its formal (v + w), on the
 * classical path of the table dispatch (c is classical), so its _t clone keeps the rule-18 twin, which frees what it
 * zeroes. (A _t clone measuring a formal measures a kept copy and has no twin, CQ_spec 96c7bc5: table_twin_measure's g.) */
__attribute__((noinline)) static int g(int v, int w) { return cq_measure(v + w) + w; }
__attribute__((noinline)) static int h(int v, int w) { return v - w; }
static int (*const tab[2])(int, int) = {g, h};
int q12(int x0, int w0, double tx, double ty, int c) {
  int x = x0, w = w0;
  cq_theta(&x, tx);
  cq_theta(&w, ty);
  int r = tab[c & 1](x, w);
  return cq_measure(r * r);
}
