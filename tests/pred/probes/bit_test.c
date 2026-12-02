#include "CQ.h"
#include <stdint.h>
// USERCHECK sign_ge
// USERCHECK sign_lt
// USERCHECK sign_ge_false
// USERCHECK mid_bit
// USERCHECK mid_value
// USERCHECK low_bit
// cq-810fs: a test of one bit of a register reads the bit into a fresh i1 rail (lshr_hl / and_hl, trunc), never a
// compare template. (int16_t)rem >= 0 is icmp sgt rem, -1; (rem & 0x8000) != 0 and (rem >> 15) fold to the sign test.
bool sign_ge(unsigned short r) {
  unsigned short rem = r; cq_theta(&rem, 0.4);
  bool b = 0;
  if ((int16_t)rem >= 0) cq_theta(&b, 0.7);
  return b;
}
bool sign_lt(unsigned short r) {
  unsigned short rem = r; cq_theta(&rem, 0.4);
  bool b = 0;
  if ((int16_t)rem < 0) cq_theta(&b, 0.7);
  return b;
}
bool sign_ge_false(unsigned short r) {
  unsigned short rem = r; cq_theta(&rem, 0.4);
  bool b = 0;
  if ((rem & 0x8000) != 0) cq_theta(&b, 0.7);
  return b;
}
bool mid_bit(unsigned short r) {
  unsigned short rem = r; cq_theta(&rem, 0.4);
  bool b = 0;
  if ((rem & 0x10) != 0) cq_theta(&b, 0.7);
  return b;
}
bool mid_value(unsigned short r) {
  unsigned short rem = r; cq_theta(&rem, 0.4);
  return (rem >> 3) & 1;
}
bool low_bit(unsigned short r) {
  unsigned short rem = r; cq_theta(&rem, 0.4);
  bool b = 0;
  if (rem & 1) cq_theta(&b, 0.7);
  return b;
}
