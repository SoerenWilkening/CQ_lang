/* tests/bus-alloc: CR rule 20 (c) (cq-q4yi5): an internal non-constant global whose every store, in every clone the
   test asks, is a plain store of a classical value is host-resident: a load at a classical address under a quantum
   predicate is the host load and its angle classical. One store of a rail, one under a quantum predicate, or one in
   a _ctl clone demotes the global to the bus in every clone. Each entry's own table clones (not address-taken) are
   not asked.
   Regenerate hostglobal.O1.ll: clang -O1 -S -emit-llvm -include CQ.h hostglobal.c -o hostglobal.O1.ll (LLVM 19.1.7,
   corpus triple). */
#include <math.h>
#include <stdbool.h>

static double tab[4], tabq[4], tabp[4], tabc[4];

__attribute__((noinline)) static void fill_c(int s, double v) { tabc[s & 3] = v; }

/* filled by plain stores, read under a quantum predicate: host loads, classical angles */
int hg_host(int a) {
    for (int s = 0; s < 4; s++) tab[s] = 0.25 * (s + 1);
    bool q = a & 1;
    cq_theta(&q, 0.25);
    bool x = 0;
    for (int s = 1; s < 4; s++)
        if (q) cq_theta(&x, tab[s]);
    return cq_measure(q) + cq_measure(x);
}

/* a rail stored into tabq: the bus */
int hg_rail(int a) {
    for (int s = 0; s < 4; s++) tabq[s] = 0.25 * (s + 1);
    bool q = a & 1;
    cq_theta(&q, 0.25);
    tabq[a & 3] = q ? 0.5 : 0.75;
    bool x = 0;
    for (int s = 1; s < 4; s++)
        if (q) cq_theta(&x, tabq[s]);
    return cq_measure(q) + cq_measure(x);
}

/* a store under a quantum predicate into tabp: the bus */
int hg_pred(int a) {
    for (int s = 0; s < 4; s++) tabp[s] = 0.25 * (s + 1);
    bool q = a & 1;
    cq_theta(&q, 0.25);
    if (q) tabp[(a >> 1) & 3] = 0.125;
    bool x = 0;
    for (int s = 1; s < 4; s++)
        if (q) cq_theta(&x, tabp[s]);
    return cq_measure(q) + cq_measure(x);
}

/* a callee that reads tabi plainly: its twin reads it again, so a plain store into tabi is the memory version change
   rule 5 places the twin before (or keeps the result) */
static int tabi[4];
__attribute__((noinline)) static int rd_i(int q) { return q ^ tabi[1]; }
int hg_twin(int a) {
    for (int s = 0; s < 4; s++) tabi[s] = s + 1;
    int q = 0;
    cq_theta(&q, 0.0);
    q ^= a & 3;
    int r = rd_i(q);
    tabi[1] = a >> 2;
    if (r == tabi[2]) cq_phi(M_PI);
    return cq_measure(q);
}

/* a plain store in fill_c, whose _ctl clone the quantum predicate reaches: the bus */
int hg_ctl(int a) {
    for (int s = 0; s < 4; s++) fill_c(s, 0.25 * (s + 1));
    bool q = a & 1;
    cq_theta(&q, 0.25);
    if (q) fill_c(a >> 1, 0.125);
    bool x = 0;
    for (int s = 1; s < 4; s++)
        if (q) cq_theta(&x, tabc[s]);
    return cq_measure(q) + cq_measure(x);
}
