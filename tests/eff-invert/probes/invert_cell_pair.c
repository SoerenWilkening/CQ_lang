/* cq-ghz2x n5 (CR rule 5 Same cell, Distinct cells, owner 2026-12-01): cq_invert(f); f with f a classically bounded loop
 * over two struct fields that -O1 carries as header phis with a store per trip. The fields are one SSA base with
 * constant, non-overlapping offsets, so they are distinct cells: each field is a cell chain updated in place every trip
 * (the m step under the branch on pick, pick's bool xor at the latch), the other cell's store between a chain value and
 * its reader is no change of it, and the other readers (the branch on pick, m == list[i]) read plain loads un-copied
 * in the trip. Was a kept store per trip and kept carried rails: the region was no adjoint (the state simulator's
 * result depended on the seed). CELL_CHAINS in run_eff_invert.py checks the form.
 * icp_same: one base pointer. icp_two: the fields through two pointer arguments (no compile-time distinction: as
 * written). icp_over: m written through a 16-bit member over both fields (overlapping ranges: as written). */
#include "CQ.h"
#include <stdbool.h>
#define M 2
typedef struct { unsigned char m; bool pick; } node;
typedef union { node f; unsigned short w; } pair;
__attribute__((noinline)) static void same(node *x, const unsigned char *list) {
  cq_theta(&x->pick, 1.0);
  for (int i = 0; i < M; i++) { if (x->pick) x->m ^= list[i]; x->pick ^= (x->m == list[i]); }
}
__attribute__((noinline)) static void two(unsigned char *m, bool *pick, const unsigned char *list) {
  cq_theta(pick, 1.0);
  for (int i = 0; i < M; i++) { if (*pick) *m ^= list[i]; *pick ^= (*m == list[i]); }
}
__attribute__((noinline)) static void over(pair *x, const unsigned char *list) {
  cq_theta(&x->f.pick, 1.0);
  for (int i = 0; i < M; i++) { if (x->f.pick) x->w ^= list[i]; x->f.pick ^= (x->f.m == list[i]); }
}
int icp_same(int s) {
  unsigned char list[M] = {10, 13};
  node x = {0, 0};
  cq_theta(&x.m, 0.0); cq_theta(&x.pick, 0.0);
  x.m ^= s;
  cq_invert_begin(); same(&x, list); cq_invert_end(); same(&x, list);
  return cq_measure(x.m) | cq_measure(x.pick) << 8;
}
int icp_two(int s) {
  unsigned char list[M] = {10, 13};
  node x = {0, 0};
  cq_theta(&x.m, 0.0); cq_theta(&x.pick, 0.0);
  x.m ^= s;
  cq_invert_begin(); two(&x.m, &x.pick, list); cq_invert_end(); two(&x.m, &x.pick, list);
  return cq_measure(x.m) | cq_measure(x.pick) << 8;
}
int icp_over(int s) {
  unsigned char list[M] = {10, 13};
  pair x = {{0, 0}};
  cq_theta(&x.f.m, 0.0); cq_theta(&x.f.pick, 0.0);
  x.f.m ^= s;
  cq_invert_begin(); over(&x, list); cq_invert_end(); over(&x, list);
  return cq_measure(x.f.m) | cq_measure(x.f.pick) << 8;
}
