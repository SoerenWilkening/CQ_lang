/* tests/chk-kept, CR rule 18: a lost twin the leak rule must reject; see the mutant in test_kept.py. */
int T[4] = {5, 7, 11, 13};   /* no constant: a constant table at a quantum index is no bus load (cq-xdp8z) */
int cell;
__attribute__((noinline)) int rd(int x) { return T[x & 3] + x; }
int p5(int x0, double t) { int x = x0; cq_theta(&x, t);
  int y = rd(x) & 6; int m = cq_measure(y);
  cell = 1;
  int z = rd(x + 1) & 5;
  return m + cq_measure(z); }
