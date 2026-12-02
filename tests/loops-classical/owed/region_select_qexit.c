/* owed (open): a select-of-an-update loop in a cq_invert region where Plugin.cpp selectOfUpdate does not apply (a
 * classical bound and a quantum exit, rule 14 case 3). planRegionRegisters asks for the latch as the only live exit, so
 * the loop takes the generic push/pop form, whose reversal inside the region computes F, not F^-1 (CR rule 17
 * Registers). cqcheck user --entry sou_qexit fails (measurement 0); without the break (selectOfUpdate applies) it passes. */
static const unsigned char W[4] = {5, 16, 19, 30};

unsigned sou_qexit(_Bool q0, double th, unsigned char r0, double ph, unsigned n) {
  _Bool q = q0; cq_theta(&q, th);
  unsigned char rem = r0; cq_theta(&rem, ph);
  cq_invert_begin();
  for (unsigned i = 0; i < (n & 3); i++) {
    rem -= W[i];
    if ((rem >> 7) & 1) cq_phi(0.25);
    rem += q ? 0 : W[i];
    if (q && i == 1) break;
  }
  cq_invert_end();
  return cq_measure(rem);
}
