/* tests/bus-alloc: CR rule 20 Host-resident (cq-cqt5b): a load of a constant global at a classical address is a
   classical host load under a quantum predicate too, and reads 0 where its range is outside the object.
   Regenerate hostload.O1.ll: clang -O1 -S -emit-llvm -include CQ.h hostload.c -o hostload.O1.ll (LLVM 19.1.7, corpus triple). */
#include <stdbool.h>
#define N 8
typedef unsigned _BitInt(8) reg;
reg cq_theta_reg(reg x, double angle);
reg cq_measure_reg(reg x);
static const reg WT[N] = {5u, 16u, 16u, 19u, 19u, 30u, 20u, 30u};
static const double TH[N] = {0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8};
static const int T[N] = {3, 1, 4, 1, 5, 9, 2, 6};

/* the merge under the quantum flag takes the loaded byte as a literal */
int hl_table(int a, int r0) {
    bool one = a & 1;
    cq_theta(&one, 0.25);
    reg rem = cq_theta_reg((reg)r0, 0.25);
    for (int i = 0; i < N; i++) rem -= one ? WT[i] : (reg)0;
    return cq_measure(one) + (int)cq_measure_reg(rem);
}

/* an angle loaded at a classical address is a classical angle */
int hl_angle(int a) {
    bool q = a & 1;
    cq_theta(&q, 0.25);
    bool x = 0;
    for (int i = 0; i < N; i++)
        if (q) cq_theta(&x, TH[i]);
    return cq_measure(q) + cq_measure(x);
}

/* k >= 4: an index about 4 GiB below T (in macOS's __PAGEZERO). C loads it only where q is 1 (outside the domain
   there); the lowered program loads it where q is 0 too, reads 0 and does not fault */
int hl_oob(int k) {
    long i = k < 4 ? k : (long)k - 0x40000000L;
    bool q = 0;
    cq_theta(&q, 0.25);
    int r = 0;
    if (q) r = T[i];
    return cq_measure(r) + cq_measure(q);
}
