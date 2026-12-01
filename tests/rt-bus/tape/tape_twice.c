/* tests/rt-bus/tape (cq-4xyix): two runs of a tape region on one tape; the second store finds its slot holding the
 * first's displaced 0 and leaves x on the tape, so the tape is not clean at exit when x != 0. */
#include "CQ.h"
int g;
int tape_twice(int x) {
  cq_tape_begin(1);
  g = x;
  cq_tape_end();
  cq_tape_begin(1);
  g = x + 1;
  cq_tape_end();
  return g;
}
