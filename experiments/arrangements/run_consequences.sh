#!/bin/zsh
# Native reference, then each program with the plugin in build/ (new) on the replay backend; qcount also on the count
# backend, with build/ and with build-m7/ (ref, all-ones clones).
T=${0:A:h}
W=/Users/sorenwilkening/Desktop/Projects/CQ_lang
CL=/usr/local/opt/llvm@19/bin/clang
cd $T
export LIB=qlib ROOTS='evaluate\nsum\n'
for P in qmem qclassic qclassic3 qcount; do
  $CL -O1 -DNATIVE $P.c qlib.c -o native_$P
  echo "== $P native: $(./native_$P; echo "exit $?")"
  echo "-- new replay"; PROG=$P zsh build.sh new $W/build replay
  echo "   calls in main:"; awk '/^define .*@main\(/,/^}/' out/$P-new-replay/prog.ll | grep -o "call [^@]*@[a-z_0-9]*\(evaluate\|sum\)[a-z_0-9]*(" | sort | uniq -c
done
for b in new:build ref:build-m7; do
  echo "== qcount $b count"; PROG=qcount zsh build.sh ${b%%:*} $W/${b#*:} count
  [ ${b%%:*} = ref ] && { PROG=qcount zsh build.sh ref $W/build-m7 replay; awk '/^define .*@main\(/,/^}/' out/qcount-ref-replay/prog.ll | grep -o "call [^@]*@[a-z_0-9]*sum[a-z_0-9]*(" | sort | uniq -c; }
done
