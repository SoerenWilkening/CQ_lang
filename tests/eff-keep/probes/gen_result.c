/* gen_result.c: a call result XORed into a variable on a tape, used, then XORed out by the inverse run on the same tape
 * (the Algorithms walk's compute-use-uncompute of a generator). size holds rule-5 garbage made from the callee's tape
 * rail, which the inverse run zeroes: its _unc after the end no longer cleans it, so the xor in the region is the
 * register's gate (CR rule 17 Registers) and size reads 0 after the end. Before the fix: size kept the forward value. */
#include <math.h>
#include <stdbool.h>

static int sz[4] = {2, 1, 0, 2};
__attribute__((noinline)) int genr(unsigned char *b) { return sz[*b]; }
/* g_list: a generator that also stores a list in a rolled loop writes memory, so its `_keep` clone has no twin and swaps
 * its table result (a rule-6 image) into a tape rail (CR rule 5 Call result); the inverse run swaps it back before it
 * undoes what made it. Before the checker fix: dirty_free of that image at 0 (the replay took the copy-in as no write). */
static unsigned char tab[4][2] = {{1, 2}, {3, 0}, {0, 0}, {2, 1}};
__attribute__((noinline)) int gen(unsigned char *b, unsigned char l[2]) {
    for (int i = 0; i < 2; i++) l[i] = tab[*b][i];
    return sz[*b];
}

int g_res(void) {
    bool c = 0, b0 = 0, b1 = 0;
    cq_theta(&c, 1.0);
    cq_theta(&b0, 1.0);
    cq_theta(&b1, 1.0);
    unsigned char b = (unsigned char)(b0 + 2 * b1);
    int size = 0;
    if (c) { cq_tape_begin(1); size ^= genr(&b); cq_tape_end(); }
    if (c) { cq_invert_begin(); cq_tape_begin(1); size ^= genr(&b); cq_tape_end(); cq_invert_end(); }
    return cq_measure(size);
}

int g_list(void) {
    bool c = 0, b0 = 0, b1 = 0;
    cq_theta(&c, 1.0);
    cq_theta(&b0, 1.0);
    cq_theta(&b1, 1.0);
    unsigned char b = (unsigned char)(b0 + 2 * b1);
    unsigned char list[2] = {0};
    if (c) { cq_tape_begin(1); gen(&b, list); cq_tape_end(); }
    if (c) { cq_invert_begin(); cq_tape_begin(1); gen(&b, list); cq_tape_end(); cq_invert_end(); }
    return 8 * cq_measure(list[0]) + 64 * cq_measure(list[1]);
}

/* g_tid: the tape id is a formal. In tid_run's all-ones table clone (CR §1.4: every externally visible function has one,
 * `main` included, whose argv is then a rail) the id is quantum: that clone opens no region and is lowered as outside
 * one (SPEC_ISSUES.md). Before: the structural verifier rejected cqrt_keep_begin with a handle (the Algorithms walk's
 * test_walk with k from argv). */
__attribute__((noinline)) int tid_run(int k) {
    bool c = 0, b0 = 0, b1 = 0;
    cq_theta(&c, 1.0);
    cq_theta(&b0, 1.0);
    cq_theta(&b1, 1.0);
    unsigned char b = (unsigned char)(b0 + 2 * b1);
    int size = 0;
    if (c) { cq_tape_begin(k + 1); size ^= genr(&b); cq_tape_end(); }
    if (c) { cq_invert_begin(); cq_tape_begin(k + 1); size ^= genr(&b); cq_tape_end(); cq_invert_end(); }
    return cq_measure(size);
}
int g_tid(void) { return tid_run(2); }

/* g_loop: a rolled loop in the generator's `_keep` clone loads at a quantum address, and the loop-carried acc reads the
 * load copy, so the copy is pushed for the reverse loop (rule 6). That copy is a tape rail (CR rule 5 Tape region,
 * Load: it stays, on every path): the reverse loop un-copies the popped handle and must not free it (the Algorithms
 * chess walk: Position::legal's _keep_ctl clone, "cqrt_free of a tape rail"). */
unsigned char wt[8] = {1, 2, 3, 4, 5, 6, 7, 0};
int nscan = 3;
__attribute__((noinline)) int scan(unsigned char *b) {
    int acc = 0;
    for (int i = 0; i < nscan; i++) acc = (acc & 1) ? acc + wt[(*b + i) & 7] : acc ^ wt[(*b + i) & 7];
    return acc;
}
int g_loop(void) {
    bool c = 0, b0 = 0, b1 = 0;
    cq_theta(&c, 1.0);
    cq_theta(&b0, 1.0);
    cq_theta(&b1, 1.0);
    unsigned char b = (unsigned char)(b0 + 2 * b1);
    int size = 0;
    if (c) { cq_tape_begin(1); size ^= scan(&b); cq_tape_end(); }
    if (c) { cq_invert_begin(); cq_tape_begin(1); size ^= scan(&b); cq_tape_end(); cq_invert_end(); }
    return cq_measure(size);
}
