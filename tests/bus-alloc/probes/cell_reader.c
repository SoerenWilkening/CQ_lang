/* tests/bus-alloc (cq-xdp8z): CR rule 5's in-place form with changes (lowerWithChanges: the stores to x[1], x[2] between
   two forms on x[0]). cr_reader: the zext a form stores (x[0] after its second rotation) is read outside the chain (idx's
   or), so the step's value is bound and the zext made from it where read; before, nothing bound it. The load copy of
   x[0] the next form takes is un-copied before the form only when no value computed from it (T[idx] the sum reads after
   the store) is still to be read; before, un-copying it uncomputed T[idx] early.
   Regenerate cell_reader.O1.ll: clang -O1 -S -emit-llvm -target x86_64-apple-macosx16.0.0 -include CQ.h cell_reader.c
   -o cell_reader.O1.ll (LLVM 19.1.7). */
#include <stdbool.h>
static const unsigned char T[8] = {0, 5, 16, 21, 16, 21, 32, 37};
#define STEP \
  cq_theta(&x[0], 2.0943951023931953); cq_theta(&x[1], 2.0943951023931953); cq_theta(&x[2], 2.0943951023931953); \
  idx ^= x[0] ? 1 : 0; idx ^= x[1] ? 2 : 0; idx ^= x[2] ? 4 : 0; r -= T[idx]; \
  idx ^= x[0] ? 1 : 0; idx ^= x[1] ? 2 : 0; idx ^= x[2] ? 4 : 0;
unsigned char cr_reader(void) {
  bool x[4] = {0};
  unsigned char r = 0, idx = 0;
  STEP
  STEP
  STEP
  for (int i = 0; i < 4; i++) r += cq_measure(x[i]);
  return (unsigned char)(cq_measure(r) + cq_measure(idx));
}
