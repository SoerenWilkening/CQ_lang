/* tests/loops-classical probe (CR rule 6 in a classically bounded loop, rules 14, 17; owner 2026-11-29, cq-zmsl2): each
 * update of a carried register in a trip is rule 6's in-place gate on the carried rail, the same rail in every trip.
 * ip_one: one update per trip; ip_chain: two updates, a reader (the phase's flag) between them uncomputed before the
 * second gate; ip_inv: ip_chain's loop inside a cq_invert region (rule 17 reverses the gates). Each entry §6-checked.
 * Regenerate r6_inplace.O1.ll from the repository root: /usr/local/opt/llvm@19/bin/clang -O1 -S -emit-llvm
 *   -target x86_64-apple-macosx16.0.0 -I spec -include CQ.h tests/loops-classical/probes/r6_inplace.c
 *   -o tests/loops-classical/probes/r6_inplace.O1.ll */
static const unsigned char W[4] = {5, 16, 19, 30};
static const unsigned char P[4] = {18, 27, 8, 1};

unsigned ip_one(_Bool q0, double th, unsigned char a0, double ph, unsigned n) {
  _Bool q = q0; cq_theta(&q, th);
  unsigned char acc = a0; cq_theta(&acc, ph);
  for (unsigned i = 0; i < (n & 3); i++)
    acc += q ? P[i] : 0;
  return cq_measure(acc);
}

unsigned ip_chain(_Bool q0, double th, unsigned char r0, double ph, unsigned n) {
  _Bool q = q0; cq_theta(&q, th);
  unsigned char rem = r0; cq_theta(&rem, ph);
  for (unsigned i = 0; i < (n & 3); i++) {
    rem -= q ? W[i] : 0;
    if ((rem >> 7) & 1) cq_phi(0.25);
    rem += q ? 0 : P[i];
  }
  return cq_measure(rem);
}

unsigned ip_inv(_Bool q0, double th, unsigned char r0, double ph, unsigned n) {
  _Bool q = q0; cq_theta(&q, th);
  unsigned char rem = r0; cq_theta(&rem, ph);
  cq_invert_begin();
  for (unsigned i = 0; i < (n & 3); i++) {
    rem -= q ? W[i] : 0;
    if ((rem >> 7) & 1) cq_phi(0.25);
    rem += q ? 0 : P[i];
  }
  cq_invert_end();
  return cq_measure(rem);
}

/* ip_bare (cq-810fs): ip_chain with the first update unconditional. clang -O1 folds the two updates into
 * u = rem - W[i] (also read by the flag) and rem' = select q, u, rem, which is u + (q ? 0 : W[i]): the same two gates
 * on the carried rail, no select rail per trip. */
unsigned ip_bare(_Bool q0, double th, unsigned char r0, double ph, unsigned n) {
  _Bool q = q0; cq_theta(&q, th);
  unsigned char rem = r0; cq_theta(&rem, ph);
  for (unsigned i = 0; i < (n & 3); i++) {
    rem -= W[i];
    if ((rem >> 7) & 1) cq_phi(0.25);
    rem += q ? 0 : W[i];
  }
  return cq_measure(rem);
}

/* sou_after (cq-ou3wl): ip_bare's loop in a cq_invert region with u = rem - W[i] also read after the select (a phase).
 * The select is u + (q ? 0 : W[i]) all the same; the reader after its gate reads a copy of u taken before it, cleaned in
 * the trip (CR rule 17 Registers): two gates on the register's rail, reversed by the region. */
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
