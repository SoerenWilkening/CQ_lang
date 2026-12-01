/* cq-xdp8z (CR rule 17 "A value made in the region and read after its end", with rule 5): a bus load the region made and
   a value read after the end computes from is uncomputed inside the region and made again after the end (closeRegionRails),
   its address arithmetic (a GEP) with it. rld_plain: no memory version change in the region. rld_store: the region stores
   to x's cells (flush points) before it loads from a constant table, which no store can change. Before, the load crossed
   the end with its address rails, which the replay uncomputed (its _unc read another address).
   Regenerate: clang -O1 -S -emit-llvm -target x86_64-apple-macosx16.0.0 -include CQ.h region_load.c -o region_load.O1.ll
   (LLVM 19.1.7). */
#include <stdbool.h>
static const unsigned char T[8] = {3, 5, 16, 21, 16, 21, 32, 37};
unsigned char rld_plain(void) {
  bool x = 0;
  unsigned char r = 0, idx = 0;
  cq_invert_begin();
  cq_theta(&x, 1.0);
  idx ^= x;
  r -= T[idx];
  idx ^= x;
  cq_invert_end();
  return (unsigned char)(cq_measure(x) + cq_measure(r) + cq_measure(idx));
}
unsigned char rld_store(void) {
  bool x[3] = {0};
  unsigned char r = 0, idx = 0;
  cq_invert_begin();
  cq_theta(&x[0], 2.0943951023931953); cq_theta(&x[1], 2.0943951023931953); cq_theta(&x[2], 1.0);
  idx ^= x[0] ? 1 : 0; idx ^= x[1] ? 2 : 0; idx ^= x[2] ? 4 : 0;
  r -= T[idx];
  idx ^= x[0] ? 1 : 0; idx ^= x[1] ? 2 : 0; idx ^= x[2] ? 4 : 0;
  cq_invert_end();
  for (int i = 0; i < 3; i++) r += cq_measure(x[i]);
  return (unsigned char)(cq_measure(r) + cq_measure(idx));
}
