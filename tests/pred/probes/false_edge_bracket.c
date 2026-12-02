#include "CQ.h"
// USERCHECK h1
// USERCHECK h2
// USERCHECK h3
// USERCHECK h4
// cq-810fs: a cq_theta on the false edge of a quantum branch is rule 8's X bracket on the condition's rail (h1, h4),
// except where the rail is the target (h2) or the prep records an xorc under the flag (h3).
bool h1(bool r) {
  bool c = r; cq_theta(&c, 0.5);
  bool b = 0;
  if (!c) cq_theta(&b, 0.7);
  return b;
}
bool h2(bool r) {
  bool c = r; cq_theta(&c, 0.5);
  if (!c) cq_theta(&c, 0.7);
  return c;
}
unsigned char h3(bool r, unsigned char s) {
  bool c = r; cq_theta(&c, 0.5);
  unsigned char b = s;
  if (!c) { b = 9; cq_theta(&b, 0.7); }
  return b;
}
int h4(int r, int s) {
  int x = r; cq_theta(&x, 0.5);
  int y = s; cq_theta(&y, 0.2);
  if (x < 3) {} else cq_theta(&y, 0.7);
  return y;
}
