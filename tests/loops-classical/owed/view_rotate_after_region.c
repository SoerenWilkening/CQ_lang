/* owed (open, cq-2xw3d): prep after cq_invert(prep) (Algorithms/walk/repro/invert_loop_internal.c in entry form). The
 * forward prep after the end, a classically bounded loop outside any region, rotates the carried _Bool pick (an i8 header
 * phi) and xors it: lowered as trunc_i8_to_i1 of the carried rail, ry_i1_controlled on that trunc copy, zext and select,
 * all pushed and undone by the reverse loop (rule 10 through a view in a rolled loop, CR section 8).
 * cqcheck user --entry walk2 fails (measurement 1: pick). */
#include <stdbool.h>
#define M 2
typedef struct { bool h[2]; unsigned char m; bool left, pick; } node;
static void prep(node *x, const unsigned char *list, int size) {
    for (int i = 0; i < M; i++) { if (x->left) cq_theta(&x->pick, 1.0); if (x->pick) x->m ^= list[i]; x->pick ^= (x->m == list[i]); }
}
int walk2(int left, int m0, int p0) {
    unsigned char list[M];
    node x = {{0, 0}, 0, 0, 0};
    for (int i = 0; i < M; i++) { list[i] = 0; cq_theta(&list[i], 0.0); list[i] ^= 10 + 3 * i; }
    cq_theta(&x.m, 0.0); cq_theta(&x.left, 0.0); cq_theta(&x.pick, 0.0);
    x.left ^= left & 1; x.m ^= m0; x.pick ^= p0 & 1;
    cq_invert_begin(); prep(&x, list, 0); cq_invert_end(); prep(&x, list, 0);
    return cq_measure(x.m) + 256 * cq_measure(x.pick) + 512 * cq_measure(x.left);
}
