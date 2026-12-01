/* repoint.c (cq-j81zg): a tape region whose addresses and controls come from cells the region itself overwrites. The
 * inverse of a tape region is the adjoint of the circuit its forward run built: the reversed calls restore each tape
 * copy before the address or control computed from it is used. mv is Stockfish's do_move shape (reads through st,
 * then st = &newSt), from Quantum_Chess_engine/repro/tape_pointer_bound.c. */
#include <math.h>
#include <stdbool.h>

struct S { long key; int a[6]; };
struct S s0 = {7, {1, 3}}, s1 = {9, {2, 4}}, s2 = {11, {5, 6}};
struct S *p = &s0;
unsigned char g = 3, h = 1;

/* read through the old pointer, write the new object, repoint; then use the new pointer */
__attribute__((noinline)) void mv(void) { struct S *o = p; s1.key = o->key ^ 5; s1.a[1] = o->a[1] + 1; p = &s1; p->a[2] += p->a[1]; }
/* the control g > 3 is computed from the cell the arm then overwrites: with a value that keeps it on, or turns it off */
__attribute__((noinline)) void raise(void) { if (g > 3) { h += g; g = 7; } }
__attribute__((noinline)) void clamp(void) { if (g > 3) { h += g; g = 0; } }

/* forward on the tape, then the inverse on the same tape, both under c: every tape rail 0, memory as before. */
int rp_undo(void) {
    bool c = 0;
    cq_theta(&c, 1.0);
    if (c) { cq_tape_begin(1); mv(); cq_tape_end(); }
    if (c) { cq_invert_begin(); cq_tape_begin(1); mv(); cq_tape_end(); cq_invert_end(); }
    return cq_measure(c);
}

/* the walk's deeper levels: between the two runs the pointer cell is repointed where c is off. There the inverse
 * run's address rails hold other values than the forward run's, and its controlled accesses do nothing. */
int rp_ctl_off(void) {
    bool c = 0;
    cq_theta(&c, 1.0);
    if (c) { cq_tape_begin(1); mv(); cq_tape_end(); }
    if (!c) p = &s2;
    if (c) { cq_invert_begin(); cq_tape_begin(1); mv(); cq_tape_end(); cq_invert_end(); }
    return cq_measure(c);
}

/* a control computed inside the region from a cell the region overwrites: undone all the same, because the reversed
 * calls recompute it from the tape copy of the cell. */
int rp_control(void) {
    bool a = 0;
    cq_theta(&a, 1.0);
    g = a ? 5 : 2;
    cq_tape_begin(2); raise(); cq_tape_end();
    cq_invert_begin(); cq_tape_begin(2); raise(); cq_tape_end(); cq_invert_end();
    return cq_measure(a);
}

/* the same with the control off after the forward run (g = 0). The C oracle has no counterpart of the tape copy and
 * takes the run that stores nothing for the inverse (cq-4to9o): run_eff_keep.py checks the restored cells itself. */
int rp_control_flip(void) {
    bool a = 0;
    cq_theta(&a, 1.0);
    g = a ? 5 : 2;
    cq_tape_begin(3); clamp(); cq_tape_end();
    cq_invert_begin(); cq_tape_begin(3); clamp(); cq_tape_end(); cq_invert_end();
    return cq_measure(a);
}
