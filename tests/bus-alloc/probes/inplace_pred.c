/* tests/bus-alloc: CR rule 5 In-place form under a quantum predicate (cq-eo3vg). At a classical address the two swaps
   take no control and only the gate on h is controlled; at an address rail the swaps stay _controlled.
   Regenerate inplace_pred.O1.ll: clang -O1 -S -emit-llvm -include CQ.h inplace_pred.c -o inplace_pred.O1.ll (LLVM 19.1.7,
   corpus triple). */
#include <stdbool.h>
#define N 4
static const double TH[N] = {0.3, 0.5, 0.7, 0.9};

/* a classical index: qram_swap_i1_hl, ry_i1_controlled, qram_swap_i1_hl */
int ipp_classical(int a) {
    bool t = a & 1;
    cq_theta(&t, 0.25);
    bool x[N] = {0};
    for (int i = 0; i < N; i++)
        if (!t) cq_theta(&x[i], TH[i]);
    int s = cq_measure(t);
    for (int i = 0; i < N; i++) s += cq_measure(x[i]);
    return s;
}

/* the flag is a load copy of the cell the form swaps (k = 0): its _unc stays after the second swap */
int ipp_samecell(int k) {
    bool x[2] = {0};
    cq_theta(&x[0], 0.25);
    if (x[0]) cq_theta(&x[k & 1], 0.5);
    return cq_measure(x[0]) + cq_measure(x[1]);
}

/* an address rail: the swaps stay _controlled */
int ipp_rail(int a) {
    unsigned r = a & 3;
    cq_theta(&r, 0.25);
    bool t = a >> 2 & 1;
    cq_theta(&t, 0.25);
    bool x[N] = {0};
    if (t) cq_theta(&x[r & 3], 0.5);
    int s = cq_measure(t) + (int)cq_measure(r);
    for (int i = 0; i < N; i++) s += cq_measure(x[i]);
    return s;
}
