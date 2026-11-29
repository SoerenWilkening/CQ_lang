/* tests/bus-alloc: CR rule 9 (cq-eo3vg). A bus load at a classical address under a quantum predicate whose copy only the
   merge select under that predicate reads (through templates that are uncomputed) is the uncontrolled load; a copy with
   another reader (here the value of a store in the arm, a kept rail) stays the _controlled load.
   Regenerate loadrelax.O1.ll: clang -O1 -S -emit-llvm -include CQ.h loadrelax.c -o loadrelax.O1.ll (LLVM 19.1.7, corpus
   triple). */
#include <math.h>
#include <stdbool.h>
#define N 4
static const double TH[N] = {0.3, 0.5, 0.7, 0.9};

/* the repro's shape: all = all && !x[i] */
int lr_all(int a) {
    bool x[N] = {0};
    for (int i = 0; i < N; i++) cq_theta(&x[i], TH[i]);
    bool all = 1;
    for (int i = 0; i < N; i++) all = all && !x[i];
    if (all) cq_phi(M_PI);
    int s = 0;
    for (int i = 0; i < N; i++) s += cq_measure(x[i]);
    return s + (a & 0);
}

/* the copy is the value of a store in the arm: kept, the load stays _controlled */
bool G[2];
int lr_store(int a) {
    G[0] = 0;
    G[1] = 0;
    cq_theta(&G[1], 0.5);
    bool q = a & 1;
    cq_theta(&q, 0.25);
    if (q) G[0] = G[1];
    return cq_measure(q) + cq_measure(G[0]) + cq_measure(G[1]);
}
