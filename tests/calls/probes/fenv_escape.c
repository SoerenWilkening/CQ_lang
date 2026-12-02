/* tests/calls probe (cq-4e6m; CR rules 23, 24; 82 with 101): a clone carrying the floating-point environment
 * (FENV_ACCESS ON: a strict op on the quantum value) that escapes by longjmp under a quantum predicate:
 * {result, flags, escaped}. The caller has no fenv state (mode 0, an empty flags rail). fe_jb is an internal
 * global, the one setjmp's operand: rule 24's one pairing (an external jmp_buf is no pairing since 75db3ac66).
 * Regenerate: clang -O1 -S -emit-llvm fenv_escape.c -o fenv_escape.O1.ll */
#include "CQ.h"
#include <setjmp.h>
static jmp_buf fe_jb;
__attribute__((noinline)) int fe_inner(double q, double k) {
#pragma STDC FENV_ACCESS ON
  if (q * 0.5 > k) longjmp(fe_jb, 1);   /* strict fmul and fcmp before the escape decision */
  return 7;   /* nothing raising after the escape decision (cq-jwdf) */
}
int fe_escape(double x0, double th, double k) {
  double x = x0;
  cq_theta(&x, th);
  int r;
  if (setjmp(fe_jb) == 0)
    r = fe_inner(x, k) + 2;
  else
    r = -1;
  return cq_measure(r);
}
