/* gen_result.c: a call result XORed into a variable on a tape, used, then XORed out by the inverse run on the same tape
 * (the Algorithms walk's compute-use-uncompute of a generator). size holds rule-5 garbage made from the callee's tape
 * rail, which the inverse run zeroes: its _unc after the end no longer cleans it, so the xor in the region is the
 * register's gate (CR rule 17 Registers) and size reads 0 after the end. Before the fix: size kept the forward value. */
#include <math.h>
#include <stdbool.h>

static int sz[4] = {2, 1, 0, 2};
__attribute__((noinline)) int genr(unsigned char *b) { return sz[*b]; }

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
