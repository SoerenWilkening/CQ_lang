/* tests/bus-alloc: CR rule 20 (d) (cq-tx88t): main's argv memory is host-resident. argv[1] is a plain load, atoi and
   strtol of it plain host calls, a static helper's loop over it plain loads (its formal is argv-side), a helper that
   only reads (readonly, nocapture) and is also handed a local buffer reads by bus loads without demoting argv, and a
   load under a quantum predicate is the host load through __cq_argv_in's range test. No bus access reaches argv
   memory.
   Regenerate argvhost.O1.ll: clang -O1 -S -emit-llvm -include CQ.h argvhost.c -o argvhost.O1.ll (LLVM 19.1.7, corpus
   triple). */
#include <stdbool.h>
#include <stdlib.h>

__attribute__((noinline)) static void av_ry(bool *q, double a) { cq_theta(q, a); }

__attribute__((noinline)) static int av_parse(const char *s) {
    int v = 0;
    while (*s >= '0' && *s <= '9')
        v = v * 10 + (*s++ - '0');
    return v;
}

__attribute__((noinline)) static int av_first(const char *s) { return s[0]; }

int main(int argc, char **argv) {
    int size = 0;
    cq_theta(&size, 0.0);
    size ^= 2;
    bool h[4] = {0};
    char buf[4] = {'7', 0, 0, 0};
    int a = atoi(argv[1]);
    long b = strtol(argv[1], 0, 10);
    int c = argv[1][0] - '0';
    int d = av_parse(argv[1]);
    int e = av_first(argv[argc - 1]) + av_first(buf);
    for (int s = 1; s <= 3; s++)
        if (size == s) {
            int j = argv[1][1];
            av_ry(&h[(a + b + c + d + e + j + s) & 3], 0.1 * s);
        }
    return cq_measure(h[0]);
}
