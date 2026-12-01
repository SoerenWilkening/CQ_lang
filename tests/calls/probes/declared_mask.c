// cq-ec8ga (rule 27, BACKEND_ABI §3): a program's call of a listed library function goes to the listed table clone whose
// mask matches its actuals. The list names g and __cq_q_g_001_t (the library built with --cq-lib exports that clone);
// the call g(D, 4, s) has only s quantum, so it calls __cq_q_g_001_t, never the all-quantum __cq_q_g_111_t (on GSL that
// passed gsl_eigen_jacobi's pointers as quantum registers and the backend aborted on a 64-quantum-bit address).
// Regenerate:
// clang -O1 -S -emit-llvm -target x86_64-apple-macosx16.0.0 -I ../../../spec declared_mask.c -o declared_mask.O1.ll
#include "CQ.h"
double g(double *m, unsigned long n, double s);
double D[4] = {1, 2, 3, 4};
int lm(void) { double s = 0; cq_theta(&s, 1.0); return cq_measure((int)g(D, 4, s)); }
