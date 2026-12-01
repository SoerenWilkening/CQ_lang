/* walk.c (cq-4xyix, cq-ys54x): a quantum-walk level. A move applied in a tape region under a quantum control, then undone
 * by cq_invert of the same region on the same tape. The control (depth == K) is computed from a register the region
 * does not change, so the markers lie inside a quantum arm: host events on every path, the stores under the arm flag. */
#include <math.h>
#include <stdbool.h>

#define K 2
struct pos { unsigned char board[8]; unsigned char captured; unsigned char side; };
struct pos P = {{1, 2, 3, 4, 5, 6, 7, 8}, 0, 0};
struct pos Q = {{9, 10, 11, 12, 13, 14, 15, 16}, 0, 1};

__attribute__((noinline)) void do_move(struct pos *p, unsigned from, unsigned to) {
    p->captured = p->board[to & 7];
    p->board[to & 7] = p->board[from & 7];
    p->board[from & 7] = 0;
    p->side ^= 1;
}

/* forward, then the inverse on the same tape: every tape rail 0, no other rail left. */
int w_fwd_undo(void) {
    bool a = 0, b = 0, d = 0;
    cq_theta(&a, 1.0);
    cq_theta(&b, 1.0);
    cq_theta(&d, 1.0);
    unsigned from = a ? 1 : 2, to = b ? 5 : 6, depth = d ? K : K + 1;
    if (depth == K) { cq_tape_begin(K); do_move(&P, from, to); cq_tape_end(); }
    if (depth == K) { cq_invert_begin(); cq_tape_begin(K); do_move(&P, from, to); cq_tape_end(); cq_invert_end(); }
    cq_theta(&d, -1.0);
    return cq_measure(a) + cq_measure(b) + cq_measure(d);
}

/* forward only: the tape holds the old cells exactly where the control is on (no board cell holds 0). */
int w_fwd(void) {
    bool a = 0, b = 0, d = 0;
    cq_theta(&a, 1.0);
    cq_theta(&b, 1.0);
    cq_theta(&d, 1.0);
    unsigned from = a ? 1 : 2, to = b ? 5 : 6, depth = d ? K : K + 1;
    if (depth == K) { cq_tape_begin(K); do_move(&P, from, to); cq_tape_end(); }
    return cq_measure(a) + cq_measure(b) + cq_measure(d);
}

/* two tapes interleaved: tape 0 forward, tape 1 forward, tape 0 inverse, tape 1 inverse, on two positions (the
 * inverse of a run is clean when the cells it read are as it left them). */
int w_two_tapes(void) {
    bool a = 0, b = 0, d = 0;
    cq_theta(&a, 1.0);
    cq_theta(&b, 1.0);
    cq_theta(&d, 1.0);
    unsigned from = a ? 1 : 2, to = b ? 5 : 6, depth = d ? K : K + 1;
    if (depth == K) {
        cq_tape_begin(0); do_move(&P, from, to); cq_tape_end();
        cq_tape_begin(1); do_move(&Q, to, from); cq_tape_end();
        cq_invert_begin(); cq_tape_begin(0); do_move(&P, from, to); cq_tape_end(); cq_invert_end();
        cq_invert_begin(); cq_tape_begin(1); do_move(&Q, to, from); cq_tape_end(); cq_invert_end();
    }
    cq_theta(&d, -1.0);
    return cq_measure(a) + cq_measure(b) + cq_measure(d);
}

/* the walk's own order on one position: level K, level K+1, undo K+1, undo K. */
int w_nested(void) {
    bool a = 0, b = 0, d = 0;
    cq_theta(&a, 1.0);
    cq_theta(&b, 1.0);
    cq_theta(&d, 1.0);
    unsigned from = a ? 1 : 2, to = b ? 5 : 6, depth = d ? K : K + 1;
    if (depth == K) {
        cq_tape_begin(K); do_move(&P, from, to); cq_tape_end();
        cq_tape_begin(K + 1); do_move(&P, to, 3); cq_tape_end();
        cq_invert_begin(); cq_tape_begin(K + 1); do_move(&P, to, 3); cq_tape_end(); cq_invert_end();
        cq_invert_begin(); cq_tape_begin(K); do_move(&P, from, to); cq_tape_end(); cq_invert_end();
    }
    cq_theta(&d, -1.0);
    return cq_measure(a) + cq_measure(b) + cq_measure(d);
}
