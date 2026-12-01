/* tests/bus-alloc: CR rule 20 (d) (cq-tx88t): a rail stored into argv memory puts it on the bus: argv[1] is a bus load
   of a pointer and the angle read back from it an angle rail.
   Regenerate argvdemote.O1.ll: clang -O1 -S -emit-llvm -include CQ.h argvdemote.c -o argvdemote.O1.ll (LLVM 19.1.7,
   corpus triple). */
#include <stdbool.h>

int main(int argc, char **argv) {
    bool b = 0;
    cq_theta(&b, 0.3);
    argv[1][0] = '0' + b;
    bool h = 0;
    cq_theta(&h, (argv[1][0] - '0') * 0.5);
    return cq_measure(h);
}
