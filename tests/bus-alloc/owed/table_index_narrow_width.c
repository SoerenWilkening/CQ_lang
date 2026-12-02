#include <stdint.h>
#include <stdbool.h>
static const uint8_t WS[8]={3,5,7,11,13,17,19,23};
int main(void){ bool x[3]={0}; uint8_t rem=0; for(int i=0;i<3;i++) cq_theta(&x[i],0.3+0.1*i);
#ifdef INV
  cq_invert_begin();
#endif
  { uint8_t idx = (uint8_t)(x[0] | (x[1]<<1) | (x[2]<<2)); rem -= WS[idx]; }
#ifdef INV
  cq_invert_end();
#endif
  int s=0; for(int i=0;i<3;i++) s+=cq_measure(x[i]); return s+(int)cq_measure(rem); }
