#include <stdint.h>
#include <stdbool.h>
static const uint8_t WS[8]={3,5,7,11,13,17,19,23};
int main(void){ bool x[3]={0}; uint8_t rem=0; for(int i=0;i<3;i++) cq_theta(&x[i],0.3+0.1*i);
#ifdef INV
  cq_invert_begin();
#endif
  { uint8_t idx = 0; idx ^= x[0] ? 1 : 0; idx ^= x[1] ? 2 : 0; idx ^= x[2] ? 4 : 0; rem -= WS[idx]; idx ^= x[0] ? 1 : 0; idx ^= x[1] ? 2 : 0; idx ^= x[2] ? 4 : 0; }
#ifdef INV
  cq_invert_end();
#endif
  int s=0; for(int i=0;i<3;i++) s+=cq_measure(x[i]); return s+(int)cq_measure(rem); }
