#!/bin/zsh
# run_consequences.sh for qcount3 alone.
T=${0:A:h}; W=${T:h:h}
CL=/usr/local/opt/llvm@19/bin/clang
cd $T
export LIB=qlib ROOTS='evaluate\nsum\n'
for P in qcount3; do
  $CL -O1 -DNATIVE $P.c qlib.c -o native_$P
  echo "== $P native: $(./native_$P; echo "exit $?")"
  echo "-- new replay"; PROG=$P zsh build.sh new $W/build replay
  echo "   calls in main:"; awk '/^define .*@main\(/,/^}/' out/$P-new-replay/prog.ll | grep -o "call [^@]*@[a-z_0-9]*\(evaluate\|sum\)[a-z_0-9]*(" | sort | uniq -c
done
echo "== qcount3 new count"; PROG=qcount3 zsh build.sh new $W/build count
