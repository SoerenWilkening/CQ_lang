/* kept_store_undo.c (cq-4xyix): the Quantum_Chess_engine repro (repro/kept_store_undo.c, mode 0) with its undo as the
 * adjoint run of a tape region (CR rule 5 Tape region, rule 17 Memory), in standard-C entry form. c = |+>; under c,
 * "redo" (cell = 5, an overwriting store: Stockfish's board[to] = pc) on one byte cell inside tape 1, then the same code
 * inverted on tape 1; then c is rotated back. The tape region leaves no kept rail but its tape rail, and the adjoint run
 * returns that rail to |0>, so c returns to |0> on every shot. Mode 1 (cell ^= 5) is keep.c's ka_xor: the repro's
 * classical mode branch around two cq_invert regions trips rule 17's invert-register-freed check with or without tape
 * markers (a separate, pre-existing issue). */
#include <math.h>
#include <stdbool.h>
#include <stdio.h>
unsigned char cell;
__attribute__((noinline)) void redo_store(bool c) { if (c) cell = 5; }
int main(void) {
    bool c = 0;
    cq_theta(&c, M_PI / 2);
    cq_tape_begin(1); redo_store(c); cq_tape_end();
    cq_invert_begin(); cq_tape_begin(1); redo_store(c); cq_tape_end(); cq_invert_end();
    cq_theta(&c, -M_PI / 2);
    printf("%d\n", (int)cq_measure(c));
    return 0;
}
