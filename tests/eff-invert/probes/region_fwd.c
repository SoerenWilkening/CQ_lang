/* cq-osn64 (CR rule 17 Registers, rule 6): a register updated by a forward loop, the same loop inside a cq_invert region and
 * the same loop again after the end. The third loop's carried value starts from the region loop's image: a reader after the
 * end, not the merge of a tail split, so the region's update is its in-place gate with no "lowered out of place" note.
 * rf_call: the same under a quantum branch (its _ctl clone: the region's gate under the control's select).
 * Regenerate region_fwd.O1.ll from the repository root: /usr/local/opt/llvm@19/bin/clang -O1 -S -emit-llvm
 *   -target x86_64-apple-macosx16.0.0 -I spec -include CQ.h tests/eff-invert/probes/region_fwd.c
 *   -o tests/eff-invert/probes/region_fwd.O1.ll */
#include <stdint.h>
static const uint16_t W[4] = {5, 6, 7, 9};

__attribute__((noinline)) unsigned rf_fwd(uint16_t r0, double tr, double t) {
  uint16_t r = r0;
  cq_theta(&r, tr);
  _Bool x[4] = {0, 0, 0, 0};
  for (int i = 0; i < 4; i++) { cq_theta(&x[i], t); r -= x[i] ? W[i] : 0; }
  cq_invert_begin();
  for (int i = 0; i < 4; i++) { cq_theta(&x[i], t); r -= x[i] ? W[i] : 0; }
  cq_invert_end();
  for (int i = 0; i < 4; i++) { cq_theta(&x[i], t); r -= x[i] ? W[i] : 0; }
  return cq_measure(r) + cq_measure(x[0]) + cq_measure(x[1]) + cq_measure(x[2]) + cq_measure(x[3]);
}

unsigned rf_call(_Bool q0, double tq, uint16_t r0, double tr, double t) {
  _Bool q = q0;
  cq_theta(&q, tq);
  unsigned v = 0;
  if (q) v = rf_fwd(r0, tr, t);
  return v + cq_measure(q);
}
