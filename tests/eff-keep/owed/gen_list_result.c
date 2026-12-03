/* Open (no bead: agents do not file): a `_keep` clone that stores a list in a rolled loop and then returns a table
 * lookup, run on a tape and then inverted on it. `cqcheck user --light --entry g_dead` fails on every c = 1 sample with
 * dirty_free of an i32 rail that reads 0 at its free but is not known-basis (CR §0) on our side; plugin main ff2e7daac
 * and after the fix of `size ^= f()` alike. The same callee with only the loop (stores) or only the lookup passes.
 * Not yet reduced past this; not yet decided whether the rail is the clone's table result (%39, swapped into the
 * tape rail) and whether the checker's known-basis rule or the lowering is wrong. */
#include <math.h>
#include <stdbool.h>
static unsigned char tab[4][2] = {{1, 2}, {3, 0}, {0, 0}, {2, 1}};
static int sz[4] = {2, 1, 0, 2};
__attribute__((noinline)) int gen(unsigned char *b, unsigned char l[2]) {
    for (int i = 0; i < 2; i++) l[i] = tab[*b][i];
    return sz[*b];
}
int g_dead(void) {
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
