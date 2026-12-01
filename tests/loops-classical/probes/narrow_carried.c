/* tests/loops-classical probe (cq-1arj3, CR rules 3, 6, 14): a register carried through a classically bounded loop at a
 * wider type than its own (clang -O1 widens unsigned _BitInt(15) to i16 this way: a zext on entry, a trunc or a mask of
 * its low bits around the updates) is the register at its own width, updated in place on its rail every trip.
 * nc_sub: a uint16_t register carried as uint32_t, read after the loop through a trunc; nc_mask: masked to 16 bits every
 * trip and compared after the loop (the phase's flag). Each entry §6-checked; no add/sub/zext/trunc template of the register.
 * Regenerate narrow_carried.O1.ll from the repository root: /usr/local/opt/llvm@19/bin/clang -O1 -S -emit-llvm
 *   -target x86_64-apple-macosx16.0.0 -I spec -include CQ.h tests/loops-classical/probes/narrow_carried.c
 *   -o tests/loops-classical/probes/narrow_carried.O1.ll */
#include <stdint.h>
static const uint16_t W[4] = {5, 600, 7000, 9};
static const uint16_t P[4] = {40000, 27, 8000, 1};

unsigned nc_sub(_Bool q0, double th, uint16_t r0, double ph, unsigned n) {
  _Bool q = q0; cq_theta(&q, th);
  uint16_t r = r0; cq_theta(&r, ph);
  uint32_t acc = r;
  for (unsigned i = 0; i < (n & 3); i++)
    acc -= q ? W[i] : 0;
  return cq_measure((uint16_t)acc);
}

unsigned nc_mask(_Bool q0, double th, uint16_t r0, double ph, unsigned n) {
  _Bool q = q0; cq_theta(&q, th);
  uint16_t r = r0; cq_theta(&r, ph);
  uint32_t acc = r;
  for (unsigned i = 0; i < (n & 3); i++)
    acc = (acc + (q ? P[i] : 0)) & 0xffff;
  if (acc > 30000) cq_phi(0.5);
  return cq_measure((uint16_t)acc);
}
