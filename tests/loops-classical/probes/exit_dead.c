/* tests/loops-classical probe (cq-cd38g; CR rules 6, 14 case 1): a classical loop carrying a quantum value with three
 * exits, only one of which returns it. Two exits meet at a block that returns only classical values; the rail holding
 * x's final value once stayed live on those paths ("leaves 1 rail live at exit"). Checked against the C program.
 * Regenerate:
 * clang -O1 -S -emit-llvm -target x86_64-apple-macosx16.0.0 -I ../../../spec exit_dead.c -o exit_dead.O1.ll */
#include "CQ.h"
unsigned f(unsigned x0, double th, unsigned a, unsigned b)
{
  unsigned x = x0;
  cq_theta(&x, th);
  unsigned ah;
  a = a % 16 + 1;
  for (;;) {
    if (a < 4) { ah = a * 3; break; }
    x += a;
    if (a == 9) return x;
    if (b < 4) { ah = b; break; }
    a = a - 1;
  }
  return a + b + ah;
}
