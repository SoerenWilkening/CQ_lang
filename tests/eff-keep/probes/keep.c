/* keep.c (cq-4xyix): CR rule 5 Tape region and rule 17 Memory. Each entry runs a region R on a tape, then cq_invert(R)
 * on the same tape (DO_UNDO). */
#include <math.h>
#include <stdbool.h>
#include <string.h>

#define DO_UNDO(id, R)                                                                                                   \
    do {                                                                                                                 \
        cq_tape_begin(id); R; cq_tape_end();                                                                             \
        cq_invert_begin(); cq_tape_begin(id); R; cq_tape_end(); cq_invert_end();                                         \
    } while (0)

unsigned char cell;
unsigned char arr[4];
__attribute__((noinline)) void redo_store(bool c) { if (c) cell = 5; }
__attribute__((noinline)) void redo_xor(bool c) { if (c) cell ^= 5; }

/* a: the repro in function form. */
int ka_store(void) {
    bool c = 0;
    cq_theta(&c, M_PI / 2);
    DO_UNDO(1, redo_store(c));
    cq_theta(&c, -M_PI / 2);
    return cq_measure(c);
}

/* a, mode 1: the in-place form in the callee (no tape rail). */
int ka_xor(void) {
    bool c = 0;
    cq_theta(&c, M_PI / 2);
    DO_UNDO(1, redo_xor(c));
    cq_theta(&c, -M_PI / 2);
    return cq_measure(c);
}

/* b: several stores to one cell (the load between them keeps -O1 from dropping the first) and a store under a quantum
 * condition, in the region itself. */
int kb_stores(unsigned char *p, unsigned char *q) {
    bool c = 0;
    cq_theta(&c, 1.0);
    unsigned char x = c ? 7 : 2;
    DO_UNDO(2, { *p = x; unsigned char y = *q; *p = (unsigned char)(y + x); if (c) *q = x ^ 3; });
    cq_theta(&c, -1.0);
    return cq_measure(c);
}

/* b': rule 9's merge load (a load in a quantum arm whose copy only the merge reads) stays controlled in a tape region. */
int kb_merge(unsigned char *p, unsigned char *q) {
    bool c = 0;
    cq_theta(&c, 1.0);
    DO_UNDO(7, { unsigned char t = c ? *q : 1; *p = t; });
    unsigned char u = c ? *q : 1;   /* outside a region: the uncontrolled load (rule 9) */
    p[1] = u;
    cq_theta(&c, -1.0);
    return cq_measure(c);
}

/* c: a load a store overtakes, read after the store. */
int kc_overtaken(unsigned char *p) {
    bool c = 0;
    cq_theta(&c, 1.0);
    unsigned char v = c ? 9 : 4;
    DO_UNDO(3, { unsigned char t = *p; *p = v; p[1] = (unsigned char)(t + 1); });
    cq_theta(&c, -1.0);
    return cq_measure(c);
}

/* d: a callee that stores a value it computes; called outside a region too (its plain clone keeps the value rail). */
__attribute__((noinline)) void put(unsigned char *p, unsigned char x) { *p = (unsigned char)(x * 3 + 1); }
int kd_callee(unsigned char *p) {
    bool c = 0;
    cq_theta(&c, 1.0);
    unsigned char x = c ? 6 : 1;
    DO_UNDO(4, put(p, x));
    put(p + 2, x);
    cq_theta(&c, -1.0);
    return cq_measure(c);
}

/* e: a store in a CQ_K loop with a quantum exit (its a_K kept: no bound), and a store at a quantum address. */
CQ_K(ke_loop, 3)
int ke_loop(unsigned char *p) {
    bool c = 0;
    cq_theta(&c, 1.0);
    unsigned char n = c ? 2 : 5;
    DO_UNDO(5, { for (unsigned char i = 0; i != n; i++) p[i] = (unsigned char)(i + 1); });
    cq_theta(&c, -1.0);
    return cq_measure(c);
}
int ke_addr(void) {
    bool c = 0;
    cq_theta(&c, 1.0);
    unsigned k = c ? 3 : 1;
    unsigned char v = c ? 8 : 2;
    DO_UNDO(6, arr[k & 3] = v);
    cq_theta(&c, -1.0);
    return cq_measure(c);
}

/* f: rule 22's memcpy (its byte copies tape rails) and memset (value and control rails follow their producers), under a
 * quantum condition. */
int kf_mem(unsigned char *p, unsigned char *q) {
    bool c = 0;
    cq_theta(&c, 1.0);
    unsigned char x = c ? 3 : 7;
    DO_UNDO(8, { if (c) memcpy(p, q, 7); memset(q + 8, x, 5); });
    cq_theta(&c, -1.0);
    return cq_measure(c);
}

/* h: a, with the cell holding 9 before R: only the slot R filled puts it back (the negative tests of run_eff_keep.py
 * MUTANTS: an inverse store on a fresh slot, or run forward, leaves 0 or 5). */
int kh_init(void) {
    bool c = 0;
    cq_theta(&c, M_PI / 2);
    cell = 9;
    DO_UNDO(10, redo_store(c));
    cq_theta(&c, -M_PI / 2);
    return cq_measure(c);
}

/* g (cq-ys54x): a loading callee's result read after a memory version change: copied into the tape's next rail right
 * after the call, the callee's rail zeroed by its twin there. */
__attribute__((noinline)) unsigned char get(unsigned k) { return arr[k & 3] + 1; }
__attribute__((noinline)) void mov(void) { arr[0] = arr[1]; }
int kg_result(void) {
    bool c = 0;
    cq_theta(&c, 1.0);
    unsigned k = c ? 2 : 1;
    DO_UNDO(9, { unsigned char v = get(k); mov(); arr[3] = v; });
    cq_theta(&c, -1.0);
    return cq_measure(c);
}

/* Sweep (cq-ys54x): each rule that keeps a rail, inside a tape region. */
/* h: a load copy that is a store's value rail (rule 5 sentence 1's exception outside a region). */
int kh_loadstore(unsigned char *p, unsigned char *q) {
    bool c = 0;
    cq_theta(&c, 1.0);
    unsigned char x = c ? 3 : 7;
    DO_UNDO(10, { *q = x; unsigned char t = *q; *p = t; });
    cq_theta(&c, -1.0);
    return cq_measure(c);
}

/* i: a load copy freed on one classical path and overtaken on the other. */
int ki_paths(unsigned char *p, unsigned char *q, int n) {
    bool c = 0;
    cq_theta(&c, 1.0);
    unsigned char x = c ? 3 : 7;
    DO_UNDO(11, { *p = x; unsigned char t = *p; if (n) { *q = 1; q[1] = t; } });
    cq_theta(&c, -1.0);
    return cq_measure(c);
}

/* j: a store at an address rail that is a load copy (overtaken by the store). */
unsigned char idx[4] = {1, 2, 3, 0};
int kj_addrload(void) {
    bool c = 0;
    cq_theta(&c, 1.0);
    unsigned k = c ? 2 : 1;
    unsigned char v = c ? 8 : 2;
    DO_UNDO(12, arr[idx[k & 3] & 3] = v);
    cq_theta(&c, -1.0);
    return cq_measure(c);
}

/* k: a classical-bound loop whose trips load, update and store (carried rails, pushed copies). */
int kk_classloop(unsigned char *p) {
    bool c = 0;
    cq_theta(&c, 1.0);
    unsigned char x = c ? 3 : 7;
    DO_UNDO(13, { for (int i = 0; i < 3; i++) p[i] = (unsigned char)(p[i + 1] * 2 + x); });
    cq_theta(&c, -1.0);
    return cq_measure(c);
}

/* l: recursion (one clone with an activation counter; its cut flag kept) that stores. */
__attribute__((noinline)) void rec(unsigned char *p, unsigned n) {
    if (n) { p[n & 3] = (unsigned char)n; rec(p, n - 1); }
}
int kl_rec(unsigned char *p) {
    bool c = 0;
    cq_theta(&c, 1.0);
    unsigned n = c ? 2 : 3;
    DO_UNDO(14, rec(p, n));
    cq_theta(&c, -1.0);
    return cq_measure(c);
}

/* m: rule 9's merge of a load copy a store in its arm overtakes. */
int km_merge(unsigned char *p, unsigned char *q) {
    bool c = 0;
    cq_theta(&c, 1.0);
    DO_UNDO(15, { unsigned char x; if (c) { x = *p; *p = 0; } else x = 1; *q = x; });
    cq_theta(&c, -1.0);
    return cq_measure(c);
}

/* n: a callee that writes memory and returns a quantum value (rule 18: no twin, its result kept). */
unsigned char tk[4] = {4, 5, 6, 7};
__attribute__((noinline)) unsigned char take(unsigned k) { unsigned char o = tk[k & 3]; tk[k & 3] = 0; return o; }
int kn_notwin(void) {
    bool c = 0;
    cq_theta(&c, 1.0);
    unsigned k = c ? 2 : 1;
    DO_UNDO(16, { unsigned char v = take(k); tk[(k + 1) & 3] = v; });
    cq_theta(&c, -1.0);
    return cq_measure(c);
}

/* o: a loading callee called in a rolled loop (rule 14: its result kept across the next trip's call). */
int ko_loopcall(unsigned char *p) {
    bool c = 0;
    cq_theta(&c, 1.0);
    unsigned k = c ? 2 : 1;
    DO_UNDO(17, { for (int i = 0; i < 3; i++) p[i] = get(k + i); });
    cq_theta(&c, -1.0);
    return cq_measure(c);
}

/* p: memmove under a quantum condition. */
int kp_memmove(unsigned char *p) {
    bool c = 0;
    cq_theta(&c, 1.0);
    DO_UNDO(18, { if (c) memmove(p + 1, p, 5); });
    cq_theta(&c, -1.0);
    return cq_measure(c);
}

/* q: a register updated in the region and read after it (rule 17 Registers in the inverse run). */
int kq_reg(unsigned char *p) {
    bool c = 0;
    cq_theta(&c, 1.0);
    unsigned char x = c ? 3 : 7;
    DO_UNDO(19, { unsigned char y = x; x = (unsigned char)(x + *p); p[1] = y; });
    p[2] = x;
    cq_theta(&c, -1.0);
    return cq_measure(c);
}

/* r: a callee with no twin whose result is a rule-6 image (returned directly, 204). */
__attribute__((noinline)) unsigned char bump(unsigned k) {
    unsigned char o = tk[k & 3];
    tk[k & 3] = 1;
    unsigned char x = (unsigned char)(k * 3);
    return (unsigned char)(x + o);
}
int kr_image(void) {
    bool c = 0;
    cq_theta(&c, 1.0);
    unsigned k = c ? 2 : 1;
    DO_UNDO(20, { unsigned char v = bump(k); tk[(k + 1) & 3] = v; });
    cq_theta(&c, -1.0);
    return cq_measure(c);
}
