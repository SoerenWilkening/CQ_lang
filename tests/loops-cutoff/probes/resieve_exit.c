/* tests/loops-cutoff probe (cq-3sgc3; CR rules 9, 14): GMP block_resieve, reduced. A K-loop whose only way out lies
 * behind a quantum branch, the exit test itself classical. The arm post-dominates the header, so taint once saw no
 * tainted control dependence for it or the store in it, while the trip runs it under the quantum predicate; the affine
 * exit value of i then came out one trip short (5/6 against C's 8/7). Checked against the C program.
 * Regenerate:
 * clang -O1 -S -emit-llvm -target x86_64-apple-macosx16.0.0 -I ../../../spec resieve_exit.c -o resieve_exit.O1.ll */
#include "CQ.h"
unsigned tab[4];
unsigned out[4];
int resieve(unsigned x0, double th, unsigned n)
{
  unsigned x = x0;
  cq_theta(&x, th);
  tab[0] = x & 1;
  tab[1] = (x >> 1) & 1;
  tab[2] = 1;
  tab[3] = x >> 2;
  unsigned i = 0;
  for (;;) {
    i++;
    if (tab[i & 3] & 1) {
      if (i > (n & 3))
        break;
      out[i & 3] |= i;
    }
  }
  return out[1] + out[2] + i;
}
