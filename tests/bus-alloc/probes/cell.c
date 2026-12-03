/* tests/bus-alloc: CR rules 5, 9, 20 at a classical address, the cell handle cqrt_cell_<W> (cq-iyl1a). The in-place
   form's gates act on the cell handle (no alloc, swap or free), a load copy that would be un-copied and freed is the cell
   handle, a load only measured is the measurement of the cell handle; a copy that is kept stays the _hl load.
   Regenerate cell.O1.ll: clang -O1 -S -emit-llvm -target x86_64-apple-macosx16.0.0 -include CQ.h cell.c -o cell.O1.ll
   (LLVM 19.1.7). */
#include <math.h>
#include <stdbool.h>
#define N 4
static const double TH[N] = {0.3, 0.5, 0.7, 0.9};

/* the in-place form on the cell handle (a rotation per trip), each cell measured through its cell handle */
int ce_inplace(int a) {
    bool x[N] = {0};
    for (int i = 0; i < N; i++) cq_theta(&x[i], TH[i]);
    int s = 0;
    for (int i = 0; i < N; i++) s += cq_measure(x[i]);
    return s + (a & 0);
}

/* rule 6's in-place add and xorc on the cell handle */
int ce_add(int a) {
    unsigned q = a & 15;
    cq_theta(&q, 0.25);
    unsigned y[2] = {3, 5};
    int k = a >> 4 & 1;
    y[k] += q;
    y[k] ^= 6;
    return (int)cq_measure(q) + (int)cq_measure(y[0]) + (int)cq_measure(y[1]);
}

/* under a quantum predicate: the rotation is controlled on the cell handle; the add is the composite and keeps the swaps */
int ce_pred(int a) {
    unsigned q = a & 3;
    cq_theta(&q, 0.25);
    bool t = a >> 2 & 1;
    cq_theta(&t, 0.25);
    bool x[2] = {0};
    unsigned y[2] = {1, 2};
    int k = a >> 3 & 1;
    if (t) {
        cq_theta(&x[k], 0.5);
        y[k] += q;
    }
    return cq_measure(t) + (int)cq_measure(q) + cq_measure(x[0]) + cq_measure(x[1]) + (int)cq_measure(y[0]) +
           (int)cq_measure(y[1]);
}

/* loads read through the cell handle: a template operand and a phase's rail */
int ce_load(int a) {
    bool x[N] = {0};
    for (int i = 0; i < N; i++) cq_theta(&x[i], TH[i]);
    int k = a & 3;
    if (x[k] ^ x[(k + 1) & 3]) cq_phi(M_PI);
    int s = 0;
    for (int i = 0; i < N; i++) s += cq_measure(x[i]);
    return s;
}

/* the value loaded before an in-place rotation of the same cell is read after it: it stays a load copy */
int ce_stale(int a) {
    bool x[2] = {0};
    cq_theta(&x[0], 0.5);
    int k = a & 1;
    bool v = x[k];
    cq_theta(&x[k], 0.7);
    if (v) cq_phi(M_PI);
    return cq_measure(x[0]) + cq_measure(x[1]);
}

/* a loaded value that is the value of a store stays a load copy */
bool G[2];
int ce_store(int a) {
    G[0] = 0;
    G[1] = 0;
    cq_theta(&G[a & 1], 0.5);
    G[1 - (a & 1)] = G[a & 1];
    return cq_measure(G[0]) + cq_measure(G[1]);
}

/* the in-place form inside cq_invert: the rotations on the cell handles, reversed by the backend */
int ce_invert(int a) {
    bool x[N] = {0};
    cq_invert_begin();
    for (int i = 0; i < N; i++) cq_theta(&x[i], TH[i]);
    cq_invert_end();
    int s = 0;
    for (int i = 0; i < N; i++) s += cq_measure(x[i]);
    return s + (a & 0);
}

/* a callee accessing its pointer argument at a classical index: in place, under a quantum predicate (_ctl), and a read
   whose result the caller uncomputes (the callee's twin) */
__attribute__((noinline)) static void rot(bool *p, int i, double t) { cq_theta(&p[i], t); }
__attribute__((noinline)) static bool rd(const bool *p, int i) { return p[i] ^ p[i + 1]; }
int ce_callee(int a) {
    bool x[N] = {0};
    for (int i = 0; i < N; i++) rot(x, i, TH[i]);
    bool t = a & 1;
    cq_theta(&t, 0.25);
    if (t) rot(x, a >> 1 & 3, 0.5);
    if (rd(x, a >> 3 & 1)) cq_phi(M_PI);
    int s = cq_measure(t);
    for (int i = 0; i < N; i++) s += cq_measure(x[i]);
    return s;
}

/* rule 20 Data at a classical address (cq-q4ykp): a computed integer stored is announced (__cq_data), a pointer stored
   is not (ce_pred: the composite update's rail is announced; ce_add: the cell form has no rail to announce) */
int GA, GB;
int *P[2];
long L[2];
int ce_data(int a) {
    bool t = a & 1;
    cq_theta(&t, 0.5);
    P[1] = t ? &GA : &GB;
    L[1] = (long)t + 7;
    return cq_measure(t) + (int)cq_measure(L[1]);
}
