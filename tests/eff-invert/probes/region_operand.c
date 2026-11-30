/* cq-unjzy: CR rule 17 registers. `b ^= a` on struct bool cells reaches the region as `xor a, b` (operand 0 is a), and a
 * is read after the end. Of the two operands of an add or xor the one updated in place is the one whose old value no one
 * reads after the end; updating a's rail made a and b one rail (a measured twice, b's old value lost). */
#include "CQ.h"
#include <stdbool.h>
typedef struct { bool a, b, c; } node;
static void g(node *x) { x->b ^= x->a; }
int rop_xor(void) {
  node x = {0, 0, 0};
  cq_theta(&x.a, 0.3); cq_theta(&x.b, 0.3); cq_theta(&x.c, 0.3);
  cq_invert_begin(); g(&x); cq_invert_end();
  return cq_measure(x.a) | cq_measure(x.b) << 1 | cq_measure(x.c) << 2;
}
/* the image measured before the operand */
int rop_bfirst(void) {
  node x = {0, 0, 0};
  cq_theta(&x.a, 0.3); cq_theta(&x.b, 0.3); cq_theta(&x.c, 0.3);
  cq_invert_begin(); g(&x); cq_invert_end();
  int b = cq_measure(x.b);
  return cq_measure(x.a) | b << 1 | cq_measure(x.c) << 2;
}
/* add: b += a, a read after the end */
int rop_add(void) {
  unsigned char a = 0, b = 0;
  cq_theta(&a, 0.3); cq_theta(&b, 0.7);
  cq_invert_begin(); b += a; cq_invert_end();
  return cq_measure(a) | cq_measure(b) << 8;
}
