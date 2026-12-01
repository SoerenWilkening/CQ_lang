#include "CQ.h"
#include <math.h>
#include <stdbool.h>
/* cq-oub66 (CR rule 5 scheduling invariant and Memory sentence 1, rule 14): an inline predicate over memory cells, its
   first conjuncts in straight-line code and the rest in a classical loop, read by a phase, then a later loop that rotates
   one of the cells it read (through a clone call). The predicate's temporaries and load copies are undone right before
   that loop (the first memory version change after their readers), not at the return, where the rotation would leave
   them overtaken and entangled with the cells. pc_arm: the same inside a quantum branch, where no flush runs in the arm
   and the predicate loop's deferred reverse is placed at the return unless it goes before the rotating loop.
   Repro of the quantum walk's walk_is_ref inline (Algorithms walk/walk.h, walk_reflect). */
typedef struct { bool h[3]; unsigned char m[2]; bool t[4]; } N;
__attribute__((noinline)) static void ry(bool *q, double a) { cq_theta(q, a); }
static void split(N *x, int k, int size, double a) {
  for (int s = 1; s <= 4; s++)
    if (size == s) ry(&x->h[k + 1], a * s);
}
static bool is_ref(const N *x, int k) {
  bool r = x->h[k] && !x->h[k + 1] && x->m[k] == 0;
  for (int i = 1; i < 4; i++) r = r && !x->t[i];
  return r;
}
static void init(N *x, int k) {
  for (int j = 0; j < 3; j++) { x->h[j] = 0; cq_theta(&x->h[j], 0.0); x->h[j] ^= (j == k); }
  for (int j = 0; j < 2; j++) { x->m[j] = 0; cq_theta(&x->m[j], 0.0); }
  for (int j = 0; j < 4; j++) { x->t[j] = 0; cq_theta(&x->t[j], 0.0); }
}
int pc_line(unsigned k, int sz) {
  N x;
  k &= 1;
  int size = 0; cq_theta(&size, 0.0); size ^= sz;
  init(&x, k);
  split(&x, k, size, -0.5);
  if (is_ref(&x, k)) cq_phi(M_PI);
  split(&x, k, size, 0.5);
  return 0;
}
int pc_arm(unsigned k, int sz) {
  N x;
  k &= 1;
  int size = 0; cq_theta(&size, 0.0); size ^= sz;
  init(&x, k);
  if (x.h[0] || x.h[1]) {
    split(&x, k, size, -0.5);
    if (is_ref(&x, k)) cq_phi(M_PI);
    split(&x, k, size, 0.5);
  }
  return 0;
}
