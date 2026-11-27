/* cq-avqv3 (CR rule 19 with rules 6 and 17): a Grover-style prepare, then its copy in a cq_invert region. In the table
 * clone the minted register's push at the return keeps its rule 6 clean-up there, so the chain rem0 -> rem1 -> rem2 is
 * cleaned at the return, link by link. Its twin undoes each link by its producer's _unc instead: readers first (rem2's
 * _unc reads rem1), never after the rail it reads was freed. */
#include "CQ.h"
#include <stdbool.h>
int inv_chain(void) {
  bool x0 = 0, x1 = 0;
  unsigned char rem = 0;
  cq_theta(&rem, 0.0);
  rem ^= 118;
  if (rem >= 1) cq_theta(&x0, 2.3);
  rem -= x0 ? 1 : 0;
  if (rem >= 4) cq_theta(&x1, 0.84);
  rem -= x1 ? 4 : 0;
  cq_invert_begin();
  if (rem >= 1) cq_theta(&x0, 2.3);
  rem -= x0 ? 1 : 0;
  cq_invert_end();
  return cq_measure(x0) + cq_measure(x1) + cq_measure(rem);
}
