/* owed (open): a select-of-an-update loop in a cq_invert region where u = rem - w is also read after the select (a
 * phase), so Plugin.cpp selectOfUpdate does not apply. planRegionRegisters grows a chain through add/sub/xor steps and
 * phis only (no select step), so the loop takes the generic push/pop form, whose reversal inside the region computes F,
 * not F^-1 (CR rule 17 Registers). cqcheck user --entry sou_after fails (measurement 0); the same loop outside a region
 * passes. */
static const unsigned char W[4] = {5, 16, 19, 30};

unsigned sou_after(_Bool q0, double th, unsigned char r0, double ph, unsigned n) {
  _Bool q = q0; cq_theta(&q, th);
  unsigned char rem = r0; cq_theta(&rem, ph);
  cq_invert_begin();
  for (unsigned i = 0; i < (n & 3); i++) {
    unsigned char u = rem - W[i];
    if ((u >> 7) & 1) cq_phi(0.25);
    rem = q ? u : rem;
    if (u & 1) cq_phi(0.5);
  }
  cq_invert_end();
  return cq_measure(rem);
}
