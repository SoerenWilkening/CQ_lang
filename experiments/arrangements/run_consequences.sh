#!/bin/zsh
# Native reference, then each program with the plugin in build/ (new) on the replay backend; qcount also on the count
# backend.
T=${0:A:h}; W=${T:h:h}
CL=/usr/local/opt/llvm@19/bin/clang
cd $T
export LIB=qlib ROOTS='evaluate\nsum\n'
for P in qmem qclassic qclassic3 qcount; do
  $CL -O1 -DNATIVE $P.c qlib.c -o native_$P
  echo "== $P native: $(./native_$P; echo "exit $?")"
  echo "-- new replay"; PROG=$P zsh build.sh new $W/build replay
  echo "   calls in main:"; awk '/^define .*@main\(/,/^}/' out/$P-new-replay/prog.ll | grep -o "call [^@]*@[a-z_0-9]*\(evaluate\|sum\)[a-z_0-9]*(" | sort | uniq -c
done
echo "== qcount new count"; PROG=qcount zsh build.sh new $W/build count
