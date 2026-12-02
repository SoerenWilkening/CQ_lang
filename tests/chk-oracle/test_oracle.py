#!/usr/bin/env python3
"""Unit tests of the C oracle (cq-w0-chk-oracle): small C programs, each exercising one CR §2/§6 row or
one event, compiled with clang -O1 like the corpus and run through oracle.run_samples / run_sample /
trace_sample. Needs chk-drivers' drivers.driver_source (see fixture.py)."""
from __future__ import annotations

import math
import re
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path

import fixture as fx
from cqcheck import oracle
from cqcheck.contracts import DriverSpec

TMP = Path(tempfile.mkdtemp(prefix="cqo-test."))


def compile_c(name: str, src: str) -> Path:
    d = TMP / name
    d.mkdir(exist_ok=True)
    c = d / f"{name}.c"
    c.write_text(src)
    o1 = d / f"{name}.O1.ll"
    subprocess.run([oracle._tool("clang"), "-target", "x86_64-apple-macosx16.0.0", "-O1", "-S", "-emit-llvm",
                    "-include", str(oracle.SPEC / "CQ.h"), str(c), "-o", str(o1)], check=True)
    return o1


def spec(name: str, protos: str, calls, setup: str = "") -> DriverSpec:
    """calls: [(fn, [ctype...])]"""
    return DriverSpec(name, [p.strip() + ";" for p in protos.split(";") if p.strip()], setup,
                      [{"fn": fn, "args": [{"ctype": t, "quantum": False} for t in ts]} for fn, ts in calls])


def i32(v: int) -> str:
    return "0x%08x" % (v & 0xFFFFFFFF)


def i64(v: int) -> str:
    return "0x%016x" % (v & 0xFFFFFFFFFFFFFFFF)


def f64(x: float) -> str:
    return "0x%016x" % struct.unpack("<Q", struct.pack("<d", x))[0]


def f80(x: float) -> str:
    return fx.sampling.hexw(fx.drivers.parse_ctype("long double"), fx.sampling.f80_from_float(x))


HALF = f64(0.5)


def rets(o1, sp, samples):
    out = []
    for r in oracle.run_samples(o1, sp, samples):
        assert not r.failed, (r.sample, r.reason, r.notes)
        out.append(next(e["v"] for e in r.events if e["ev"] == "ret"))
    return out


def _no_mem(outputs):
    """outputs without the memory and address tables (asserted on their own, FlatMemory below)."""
    return {k: v for k, v in outputs.items() if k not in ("mem", "objects", "regions", "k2", "reads", "skips")}


class Totalization(unittest.TestCase):
    """CR §2 rows in the C program."""

    def test_int_div_rem(self):
        o1 = compile_c("divrem", """
int sdiv_q(int x0, double t, int d) { int x = x0; cq_theta(&x, t); return x / d; }
int srem_q(int x0, double t, int d) { int x = x0; cq_theta(&x, t); return x % d; }
unsigned udiv_q(unsigned x0, double t, unsigned d) { unsigned x = x0; cq_theta(&x, t); return x / d; }
unsigned urem_q(unsigned x0, double t, unsigned d) { unsigned x = x0; cq_theta(&x, t); return x % d; }
""")
        sp = spec("divrem", "int sdiv_q(int,double,int);int srem_q(int,double,int);"
                  "unsigned udiv_q(unsigned,double,unsigned);unsigned urem_q(unsigned,double,unsigned)",
                  [("sdiv_q", ["int", "double", "int"]), ("srem_q", ["int", "double", "int"]),
                   ("udiv_q", ["unsigned", "double", "unsigned"]), ("urem_q", ["unsigned", "double", "unsigned"])])
        S = lambda c, a, b: {"call": c, "args": [i32(a), HALF, i32(b)]}
        got = rets(o1, sp, [S(0, 5, 0), S(0, -5, 0), S(0, -2**31, -1), S(0, 7, 2),
                            S(1, 5, 0), S(1, -2**31, -1), S(1, 7, -2),
                            S(2, 5, 0), S(2, 7, 2), S(3, 5, 0), S(3, 7, 4)])
        self.assertEqual(got, ["0xffffffff", "0x1", "0x80000000", "0x3",   # sdiv: -1, +1, INT_MIN, 3
                               "0x5", "0x0", "0x1",                        # srem: a, 0, 1
                               "0xffffffff", "0x3", "0x5", "0x3"])         # udiv 2^W-1; urem a

    def test_shift_amount_mod_w(self):
        o1 = compile_c("shifts", """
int shl_q(int x0, double t, int k) { int x = x0; cq_theta(&x, t); return x << k; }
long long ashr_q(long long x0, double t, int k) { long long x = x0; cq_theta(&x, t); return x >> k; }
""")
        sp = spec("shifts", "int shl_q(int,double,int);long long ashr_q(long long,double,int)",
                  [("shl_q", ["int", "double", "int"]), ("ashr_q", ["long long", "double", "int"])])
        got = rets(o1, sp, [{"call": 0, "args": [i32(3), HALF, i32(33)]},
                            {"call": 0, "args": [i32(3), HALF, i32(32)]},
                            {"call": 1, "args": [i64(-256), HALF, i32(68)]}])
        self.assertEqual(got, ["0x6", "0x3", "0xfffffffffffffff0"])   # 33 -> 1, 32 -> 0, 68 -> 4

    def test_fptoint_rows(self):
        o1 = compile_c("fpto", """
signed char s8(double x0, double t) { double x = x0; cq_theta(&x, t); return (signed char)x; }
int s32(double x0, double t) { double x = x0; cq_theta(&x, t); return (int)x; }
unsigned u32(double x0, double t) { double x = x0; cq_theta(&x, t); return (unsigned)x; }
unsigned long long u64(double x0, double t) { double x = x0; cq_theta(&x, t); return (unsigned long long)x; }
int l32(long double x0, double t) { long double x = x0; cq_theta(&x, t); return (int)x; }
unsigned long long l64(long double x0, double t) { long double x = x0; cq_theta(&x, t); return (unsigned long long)x; }
""")
        sp = spec("fpto", "signed char s8(double,double);int s32(double,double);unsigned u32(double,double);"
                  "unsigned long long u64(double,double);int l32(long double,double);"
                  "unsigned long long l64(long double,double)",
                  [("s8", ["double", "double"]), ("s32", ["double", "double"]), ("u32", ["double", "double"]),
                   ("u64", ["double", "double"]), ("l32", ["long double", "double"]),
                   ("l64", ["long double", "double"])])
        nan = math.nan
        S = lambda c, x: {"call": c, "args": [f64(x) if c < 4 else f80(x), HALF]}
        got = rets(o1, sp, [S(0, nan), S(0, 300.0), S(1, nan), S(1, 3e9), S(2, nan), S(2, -1.0),
                            S(3, nan), S(3, 2.0**63 + 4096), S(4, nan), S(4, -7.9), S(5, nan), S(5, 2.0**63)])
        # CR §2: NaN -> s8 0, s32 INT_MIN, u32 0, u64 2^63; 300.0 -> s8 44; f80: fist with indefinite.
        self.assertEqual(got, ["0x0", "0x2c", "0x80000000", "0x80000000", "0x0", "0xffffffff",
                               "0x8000000000000000", "0x8000000000001000", "0x80000000", "0xfffffff9",
                               "0x0", "0x8000000000000000"])

    def test_maxnum_fmuladd_ctz(self):
        o1 = compile_c("misc", """
double fmax_q(double x0, double t, double c) { double x = x0; cq_theta(&x, t); return __builtin_fmax(x, c); }
int ctz_q(unsigned x0, double t) { unsigned x = x0; cq_theta(&x, t); return __builtin_ctz(x); }
int abs_q(int x0, double t) { int x = x0; cq_theta(&x, t); return __builtin_abs(x); }
""")
        sp = spec("misc", "double fmax_q(double,double,double);int ctz_q(unsigned,double);int abs_q(int,double)",
                  [("fmax_q", ["double", "double", "double"]), ("ctz_q", ["unsigned", "double"]),
                   ("abs_q", ["int", "double"])])
        got = rets(o1, sp, [{"call": 0, "args": [f64(math.nan), HALF, f64(2.0)]},
                            {"call": 0, "args": [f64(-0.0), HALF, f64(0.0)]},
                            {"call": 1, "args": [i32(0), HALF]}, {"call": 2, "args": [i32(-2**31), HALF]}])
        self.assertEqual(got, ["0x4000000000000000", "0x8000000000000000", "0x20", "0x80000000"])


class Memory(unittest.TestCase):
    """CR §6: indeterminate reads and reads outside an object are 0."""

    def test_reads(self):
        o1 = compile_c("mem", """
#include <stdlib.h>
static const int T[4] = {1, 2, 3, 4};
static const int U[4] = {9, 9, 9, 9};
__attribute__((noinline)) static void put(int *a, int i, int v) { a[i] = v; }
int uninit_q(int x0, double t) { int a[4]; int x = x0; cq_theta(&x, t); put(a, x & 1, 5); return a[(x & 1) ^ 1] + U[0] - 9; }
int heap_q(int x0, double t) { int x = x0; cq_theta(&x, t); int *p = malloc(16); put(p, x & 1, x);
    int r = p[(x & 1) ^ 1]; free(p); return r; }
int table_q(unsigned x0, double t) { unsigned x = x0; cq_theta(&x, t); return T[x] + U[1] - 9; }
int store_q(unsigned x0, double t) { unsigned x = x0; cq_theta(&x, t); int a[2] = {1, 2}, b[2] = {3, 4};
    put(a, x, 7); put(b, 0, b[0]); return a[0] + a[1] + b[0] + b[1]; }
""")
        sp = spec("mem", "int uninit_q(int,double);int heap_q(int,double);int table_q(unsigned,double);"
                  "int store_q(unsigned,double)",
                  [("uninit_q", ["int", "double"]), ("heap_q", ["int", "double"]),
                   ("table_q", ["unsigned", "double"]), ("store_q", ["unsigned", "double"])])
        got = rets(o1, sp, [{"call": 0, "args": [i32(0), HALF]}, {"call": 1, "args": [i32(1), HALF]},
                            {"call": 2, "args": [i32(2), HALF]}, {"call": 2, "args": [i32(5), HALF]},
                            {"call": 2, "args": [i32(1000000), HALF]}, {"call": 3, "args": [i32(1), HALF]},
                            {"call": 3, "args": [i32(2), HALF]}, {"call": 3, "args": [i32(3), HALF]}])
        # uninit 0; heap 0; T[2] = 3; T[5] (U lies right after T) and T[10^6] read 0; an
        # out-of-object store is dropped, never landing in b.
        self.assertEqual(got, ["0x0", "0x0", "0x3", "0x0", "0x0", "0xf", "0xa", "0xa"])


    def test_byval_and_varargs_objects(self):
        # A byval parameter copy and the areas va_start points at (register save area, overflow
        # area) are objects of the callee's frame: reads there are the passed values (cq-be73).
        o1 = compile_c("byvalva", """
#include <stdarg.h>
struct big { long a[5]; };
__attribute__((noinline)) static long sumb(struct big b) { return b.a[0] + b.a[2] + b.a[4]; }
long byval_q(long x0, double t, long c) { long x = x0; cq_theta(&x, t); struct big b = {{x, 1, c, 3, 4}};
    return sumb(b); }
__attribute__((noinline)) static int vhelp(int n, va_list ap) { int s = 0; for (int i = 0; i < n; i++)
    s = s * 3 + va_arg(ap, int); return s; }
__attribute__((noinline)) static int vsum(int n, ...) { va_list ap, bp; va_start(ap, n); va_copy(bp, ap);
    int s = vhelp(n, ap); s += vhelp(n, bp); va_end(bp); va_end(ap); return s; }
int va_q(int x0, double t, int c) { int x = x0; cq_theta(&x, t); return vsum(9, x, c, 1, 2, 3, 4, 5, 6, 7); }
__attribute__((noinline)) static long double vld(int n, ...) { va_list ap; va_start(ap, n); long double s = 0;
    for (int i = 0; i < n; i++) s = s * 2 + va_arg(ap, long double); va_end(ap); return s; }
long double vld_q(long double x0, double t) { long double x = x0; cq_theta(&x, t); return vld(3, x, 1.0L, x); }
__attribute__((noinline)) static double vdbl(int n, ...) { va_list ap; va_start(ap, n); double s = 0;
    for (int i = 0; i < n; i++) s = s * 2 + va_arg(ap, double); va_end(ap); return s; }
double vdbl_q(double x0, double t) { double x = x0; cq_theta(&x, t);
    return vdbl(10, x, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 1.0, x); }
""")
        sp = spec("byvalva", "long byval_q(long,double,long);int va_q(int,double,int);"
                  "long double vld_q(long double,double);double vdbl_q(double,double)",
                  [("byval_q", ["long", "double", "long"]), ("va_q", ["int", "double", "int"]),
                   ("vld_q", ["long double", "double"]), ("vdbl_q", ["double", "double"])])
        runs = oracle.run_samples(o1, sp, [{"call": 0, "args": [i64(10), HALF, i64(20)]},
                                           {"call": 1, "args": [i32(2), HALF, i32(1)]},
                                           {"call": 2, "args": [f80(3.0), HALF]},
                                           {"call": 3, "args": [f64(1.0), HALF]}])
        for r in runs:
            self.assertFalse(r.failed, (r.sample, r.reason))
            self.assertNotIn("oob-load", r.notes)
        got = [next(e["v"] for e in r.events if e["ev"] == "ret") for r in runs]
        h = 0
        for v in [2, 1, 1, 2, 3, 4, 5, 6, 7]:
            h = h * 3 + v
        self.assertEqual(got, ["0x22", hex(2 * h), f80(3.0 * 4 + 2 + 3.0), f64(2.0**9 + 2.0**8 + 2 + 1.0)])

    def test_driver_object(self):
        # a driver object is a function-local static ("__cqo_drv_main.tab"): an object like any
        # other, readable from the program (regression of cq-8ay)
        o1 = compile_c("drvobj", "double pick_q(const double *c, double x0, double t) "
                                 "{ double x = x0; cq_theta(&x, t); return x + c[2]; }")
        sp = spec("drvobj", "double pick_q(const double*,double,double)",
                  [("pick_q", ["const double*", "double", "double"])],
                  setup="static const double tab[4] = {1, 2, 3, 4};")
        self.assertEqual(rets(o1, sp, [{"call": 0, "args": ["tab", f64(0.5), HALF]}]), [f64(3.5)])

    def test_stackrestore_ends_vlas(self):
        # cq-t3kb: llvm.stackrestore deallocates the allocas made since its stacksave, so their
        # objects end there (a read through a pointer kept past the scope is outside every object:
        # 0, oob-load), and a VLA in a loop leaves no object per trip behind: 2^20 trips, each
        # reading an older local, run within the default hang guard at a 2^20 budget (109's
        # vla_loop_q hit the guard: every access scanned one stale object per trip so far)
        o1 = compile_c("vla", """
__attribute__((noinline)) static void put(int *a, int v) { a[0] = v; }
__attribute__((noinline)) static int get(int *a) { return a[0]; }
int vla_q(int n, int m) { volatile int acc = 0;
    for (int i = 0; i < m; i++) { int v[n]; put(v, 1); acc += get(v); } return acc; }
int dangle_q(int n) { int *p; { int v[n]; put(v, 7); p = v; } return get(p); }
""")
        sp = spec("vla", "int vla_q(int,int);int dangle_q(int)",
                  [("vla_q", ["int", "int"]), ("dangle_q", ["int"])])
        self.assertIn("llvm.stackrestore", o1.read_text())
        runs = oracle.run_samples(o1, sp, [{"call": 0, "args": [i32(3), i32((1 << 20) - 1)]},
                                           {"call": 1, "args": [i32(3)]}],
                                  timeout_ms=oracle.DEFAULT_TIMEOUT_MS, tripcap=1 << 20, trips_only=True)
        self.assertEqual([r.outcome for r in runs], ["ret", "ret"], [(r.reason, r.notes) for r in runs])
        self.assertEqual([next(e["v"] for e in r.events if e["ev"] == "ret") for r in runs],
                         [hex((1 << 20) - 1), "0x0"])
        self.assertIn("oob-load", runs[1].notes)


class DefaultEnv(unittest.TestCase):
    """Owner ruling on cq-0r1i: non-constrained fp ops run round-to-nearest and raise no flags,
    whatever mode the program set; constrained ops (FENV_ACCESS) see the live mode and flags."""

    SRC = """
#include <fenv.h>
%s
double y_q(double x0, double t, double c) { double x = x0; cq_theta(&x, t); fesetround(FE_UPWARD);
    double y = x * c; fesetround(FE_TONEAREST); return cq_measure(y); }
int f_q(double x0, double t, double c) { double x = x0; cq_theta(&x, t); fesetround(FE_UPWARD);
    feclearexcept(FE_ALL_EXCEPT); double y = x * c; long long q = (long long)(y * 1e300 * 1e300);
    volatile double z = (double)(q | 1); (void)z; int f = fetestexcept(FE_ALL_EXCEPT); fesetround(FE_TONEAREST);
    return cq_measure(f); }
"""

    def run2(self, name, pragma):
        o1 = compile_c(name, self.SRC % pragma)
        sp = spec(name, "double y_q(double,double,double);int f_q(double,double,double)",
                  [("y_q", ["double", "double", "double"]), ("f_q", ["double", "double", "double"])])
        a = 1.0 + 2.0**-52
        return rets(o1, sp, [{"call": 0, "args": [f64(a), HALF, f64(a)]},
                             {"call": 1, "args": [f64(a), HALF, f64(a)]}])

    def test_plain_ops_default_env(self):
        # (1 + 2^-52)^2 = 1 + 2^-51 + 2^-104: nearest 1 + 2^-51, upward 1 + 2^-51 + 2^-52. Plain ops:
        # nearest and no flags (although the product overflows and the conversion is invalid).
        self.assertEqual(self.run2("dflenv", ""), [f64(1.0 + 2.0**-51), "0x0"])

    def test_constrained_ops_live_env(self):
        # FENV_ACCESS: the live mode rounds up; INEXACT, OVERFLOW and INVALID are observed.
        y, f = self.run2("dflenv_strict", "#pragma STDC FENV_ACCESS ON")
        self.assertEqual(y, f64(1.0 + 2.0**-51 + 2.0**-52))
        self.assertEqual(int(f, 16) & 0x29, 0x29)
class Fenv(unittest.TestCase):
    """Rule 23's fenv model in the C program (cq-fvs2): five IEEE flags, no FE_DENORMAL;
    feraiseexcept(m) is flags | m; fesetround of an invalid mode returns 1 and keeps the mode."""

    def test_fenv_calls(self):
        o1 = compile_c("fenvm", """
#include <fenv.h>
#pragma STDC FENV_ACCESS ON
int denorm_q(double x0, double t, double k) { double x = x0; cq_theta(&x, t); feclearexcept(FE_ALL_EXCEPT);
    int r = x > k; return fetestexcept(FE_ALL_EXCEPT) * 2 + r; }
int raise_q(int x0, double t) { int x = x0; cq_theta(&x, t); feclearexcept(FE_ALL_EXCEPT);
    feraiseexcept(x); return fetestexcept(FE_ALL_EXCEPT); }
int round_q(int x0, double t) { int x = x0; cq_theta(&x, t); int rc = fesetround(x); int m = fegetround();
    fesetround(FE_TONEAREST); return rc * 0x10000 + m; }
int flagset_q(int x0, double t) { int x = x0; cq_theta(&x, t); feclearexcept(FE_ALL_EXCEPT);
    feraiseexcept(FE_INEXACT | FE_INVALID); fexcept_t s; fegetexceptflag(&s, FE_INEXACT);
    feclearexcept(FE_ALL_EXCEPT); feraiseexcept(FE_UNDERFLOW); fesetexceptflag(&s, x);
    return fetestexcept(FE_ALL_EXCEPT); }
int update_q(int x0, double t) { int x = x0; cq_theta(&x, t); fenv_t e; feclearexcept(FE_ALL_EXCEPT);
    feholdexcept(&e); feraiseexcept(x); feupdateenv(&e); return fetestexcept(FE_ALL_EXCEPT); }
""")
        sp = spec("fenvm", "int denorm_q(double,double,double);int raise_q(int,double);int round_q(int,double);"
                  "int flagset_q(int,double);int update_q(int,double)",
                  [("denorm_q", ["double", "double", "double"]), ("raise_q", ["int", "double"]),
                   ("round_q", ["int", "double"]), ("flagset_q", ["int", "double"]), ("update_q", ["int", "double"])])
        S = lambda c, *a: {"call": c, "args": list(a)}
        got = rets(o1, sp, [S(0, "0x0010000000000000", HALF, f64(3.0)),   # subnormal-free normal: no flag
                            S(0, "0x0000000000000001", HALF, f64(0.0)),   # subnormal operand: DENORMAL hidden
                            S(1, i32(8), HALF), S(1, i32(0x3f), HALF),
                            S(2, i32(0x800), HALF), S(2, i32(8), HALF), S(2, i32(-1), HALF),
                            S(3, i32(0x20), HALF), S(3, i32(0x30), HALF),
                            S(4, i32(8), HALF)])
        self.assertEqual(got, ["0x0", "0x1", "0x8", "0x3d", "0x800", "0x10000", "0x10000",
                               "0x30", "0x20", "0x8"])


class ShadowPerSpecialization(unittest.TestCase):
    """CR rule 2 (cq-gsms2): one body, two specializations. The result of a call whose specialization holds it classical never
    was a rail, a read; the same function's result in the specialization that holds it as a rail is a measurement."""

    def test_read_and_measure_of_one_callee(self):
        o1 = compile_c("specsh", """
__attribute__((noinline)) static int pick(int x) { int r; if (x & 1) r = x * 3; else r = x + 1; return r; }
int both(int a, int b, double t) {
    int q = b;
    cq_theta(&q, t);
    int c = pick(a), d = pick(q);
    return cq_measure(c) + cq_measure(d);
}
""")
        sp = spec("specsh", "int both(int,int,double)", [("both", ["int", "int", "double"])])
        for a in (0, 1, 6, 7):
            ev = oracle.trace_sample(o1, sp, {"call": 0, "args": [i32(a), i32(a + 1), HALF]})
            kinds = [e["kind"] for e in ev if e["ev"] == "site" and e["kind"] != "theta"]
            self.assertEqual(kinds, ["read", "measure"], (a, ev))


class Events(unittest.TestCase):
    def test_sites_trips_ret(self):
        o1 = compile_c("ev", """
int loop_q(unsigned x0, double t, double p) {
    unsigned x = x0; int n = 0;
    cq_theta(&x, t);
    while (x > 1) { x >>= 1; n++; }
    if (n == 2) cq_phi(p);
    return cq_measure(n);
}
int header_q(unsigned x0, double t) {
    unsigned x = x0; int n = 0;
    cq_theta(&x, t);
    for (;;) { if (x == 0) break; x &= x - 1; n++; }
    return cq_measure(n);
}
void inv_q(int x0, double t) { int x = x0; cq_invert_begin(); cq_theta(&x, t); cq_invert_end(); }
""")
        sp = spec("ev", "int loop_q(unsigned,double,double);int header_q(unsigned,double);void inv_q(int,double)",
                  [("loop_q", ["unsigned", "double", "double"]), ("header_q", ["unsigned", "double"]),
                   ("inv_q", ["int", "double"])])
        pa = f64(0.25)
        tr = lambda s: oracle.trace_sample(o1, sp, s)
        trips = lambda ev: [e["n"] for e in ev if e["ev"] == "trip"]
        for x, n in [(0, 0), (1, 0), (3, 1), (4, 2), (31, 4)]:   # at most K = 4 trips: run to the end
            ev = tr({"call": 0, "args": [i32(x), HALF, pa]})
            self.assertEqual(trips(ev), [n], (x, ev))
            # a trace starts with the `enter` of the function the driver calls (compare._meas_extra: the functions an input enters)
            self.assertEqual(ev[0], {"ev": "enter", "fn": "loop_q"})
            self.assertEqual(ev[1], {"ev": "site", "fn": "loop_q", "site": 0, "kind": "theta",
                                     "angle": HALF, "reg": hex(x), "pre": hex(x)})   # pre: cq-3o3v
            phis = [e for e in ev if e["ev"] == "site" and e["kind"] == "phi"]
            self.assertEqual(len(phis), 1 if n == 2 else 0)
            if phis:
                self.assertEqual(phis[0]["angle"], pa)
                self.assertIsNone(phis[0]["reg"])
            self.assertEqual(ev[-1], {"ev": "ret", "v": hex(n)})
        for x, n in [(0, 0), (1, 1), (7, 3), (0xF, 4)]:
            self.assertEqual(trips(tr({"call": 1, "args": [i32(x), HALF]})), [n], x)
        ev = tr({"call": 2, "args": [i32(3), HALF]})
        self.assertEqual([e.get("kind", e["ev"]) for e in ev], ["invert_begin", "theta", "invert_end", "ret"])   # no cq_measure in inv_q: no enter
        self.assertIsNone(ev[-1]["v"])
        rr = oracle.run_sample(o1, sp, {"call": 0, "args": [i32(4), HALF, pa]})
        self.assertEqual(rr.side, "c")
        self.assertEqual(rr.sample, {"call": 0, "args": [i32(4), HALF, pa]})
        self.assertEqual([(r["ev"], r["kind"]) for r in rr.rotations], [("site", "theta"), ("site", "phi")])
        self.assertEqual(rr.rotations[0], {"ev": "site", "fn": "loop_q", "site": 0, "kind": "theta",
                                           "angle": HALF, "reg": hex(4), "pre": hex(4),
                                           "nmeas": 0})   # nmeas: cq-459d
        # each C measurement names its site "fn:ordinal" (rulings Q3 part 2, 306c16039)
        self.assertEqual(rr.measured, [{"h": None, "w": "i32", "v": "0x2", "cs": "loop_q:2"}])
        self.assertEqual(_no_mem(rr.outputs), {"ret": [{"call": 0, "fn": "loop_q", "v": {"w": "i32", "v": "0x2"}}],
                                               "end": "ret",
                                               "loops": [{"loop": "loop_q:%6", "act": 0, "n": 2, "capped": False}],
                                               "stdout": "", "effects": [],
                                               # rulings Q2 / cq-dbtpi (c5f7dc7eb, bf23a0f66): the host calls given
                                               # a QUANTUM object, the host calls whose result was read
                                               "q2": [], "hsread": [],
                                               "entered": ["loop_q"]})   # the functions this input enters
        self.assertEqual(rr.violations, [])
        self.assertIsNone(rr.kept)
        self.assertIsNone(rr.clean)
        rr = oracle.run_sample(o1, sp, {"call": 2, "args": [i32(3), HALF]})
        self.assertEqual([r["kind"] for r in rr.rotations], ["invert_begin", "theta", "invert_end"])
        self.assertEqual(rr.outputs["ret"], [])
        # T1.2: loop ids are "<fn>:<header>", the header label as spelled in the input .O1.ll
        text = Path(o1).read_text()
        for e in tr({"call": 0, "args": [i32(31), HALF, pa]}) + tr({"call": 1, "args": [i32(7), HALF]}):
            if e["ev"] == "trip":
                fn, hdr = e["loop"].split(":", 1)
                self.assertIn(fn, ("loop_q", "header_q"), e)
                self.assertRegex(hdr, r"^%[-\w.$]+$", e)
                body = text[text.index(f"@{fn}("):]
                body = body[:body.index("\n}")]
                self.assertRegex(body, rf"(?m)^{re.escape(hdr[1:])}:", (e, body))

    def test_flush_points_in_region(self):
        # cq-066r (CR rule 17, BACKEND_ABI 1.13): a kept store and an effect entry inside a cq_invert region log a flush; a
        # store outside a region, and an in-place update (rule 5) inside one, log none; a quantum branch that skips an arm
        # holding an effect entry logs one at the branch.
        o1 = compile_c("fl", """
int cell;
extern void sinkfx(int);
int fl_q(int x0, double t, int c) {
    int x = x0;
    cq_theta(&x, t);
    cell = c;
    int *p = &cell;
    cq_invert_begin();
    cq_theta(p, t);
    cell = x;
    if (x > 2) sinkfx(x);
    cq_invert_end();
    return cq_measure(x);
}
""")
        sp = spec("fl", "int fl_q(int,double,int)", [("fl_q", ["int", "double", "int"])])
        for x0 in (0, 5):
            ev = oracle.trace_sample(o1, sp, {"call": 0, "args": [i32(x0), HALF, i32(1)]})
            kinds = [e.get("kind", e["ev"]) for e in ev if e["ev"] in ("site", "flush")]
            # the kept store, then the effect entry reached (x0 = 5) or the arm skipped by the quantum x > 2 (x0 = 0)
            self.assertEqual(kinds, ["theta", "invert_begin", "theta", "flush", "flush", "invert_end", "measure"],
                             (x0, ev))

    def test_guard_skip_through_preheader(self):
        # cq-ly85: the guard reaches the header through a preheader block (the shape of example 55);
        # a skip reports n = 0, and a path that returns before the guard reports nothing.
        o1 = compile_c("gp", """
int gp_q(int m0, double t, int c, int early) {
    int m = m0;
    cq_theta(&m, t);
    if (early == 7) return cq_measure(m);
    int a[4] = {0, 0, 0, 0};
    for (int i = 0; i <= m; i++) a[i] = i * c;
    return cq_measure(a[m - 1]);
}
""")
        text = Path(o1).read_text()
        # the shape under test: the guard's taken edge enters a preheader that branches to the header
        self.assertRegex(text, r"br i1 %\d+, label %\d+, label %(\d+)\n\n\1:[^\n]*\n(  [^\n]*\n)*?  br label %\d+\n", text)
        sp = spec("gp", "int gp_q(int,double,int,int)", [("gp_q", ["int", "double", "int", "int"])])
        trips = lambda ev: [e["n"] for e in ev if e["ev"] == "trip"]
        for m, n in [(-1, 0), (-5, 0), (0, 1), (2, 3)]:
            ev = oracle.trace_sample(o1, sp, {"call": 0, "args": [i32(m), HALF, i32(3), i32(0)]})
            self.assertEqual(trips(ev), [n], (m, ev, text))
        for m in (-1, 2):
            ev = oracle.trace_sample(o1, sp, {"call": 0, "args": [i32(m), HALF, i32(3), i32(7)]})
            self.assertEqual(trips(ev), [], (m, ev))

    def test_fp_output_typed_and_subst(self):
        o1 = compile_c("fpout", "double id_q(double x0, double t) { double x = x0; cq_theta(&x, t); return x + 1; }")
        sp = spec("fpout", "double id_q(double,double)", [("id_q", ["double", "double"])])
        rr = oracle.run_sample(o1, sp, {"call": 0, "args": [f64(1.0), HALF]})
        self.assertEqual(rr.outputs["ret"], [{"call": 0, "fn": "id_q", "v": {"w": "f64", "v": f64(2.0)}}])
        r = oracle.run_samples(o1, sp, [{"call": 0, "args": [f64(1.0), HALF], "subst": {"id_q:0": f64(5.0)}}])[0]
        self.assertEqual(r.events[0]["reg"], f64(5.0))
        self.assertEqual(r.events[0]["pre"], f64(1.0))   # cq-3o3v: the register before the substitution
        self.assertEqual(r.events[-1]["v"], f64(6.0))


    def test_subst_per_reach(self):
        """cq-6m2 (cq-arch Z4): a list gives reach r its entry r mod len; a site with no entry keeps its
        value; reg is the chosen value; the values steer the C program (q[i] controls the next theta)."""
        o1 = compile_c("subst", """
int chain(int n, double t, double c) {
    _Bool q[8]; int s = 0;
    for (int i = 0; i < n; i++) { q[i] = 0; cq_theta(&q[i], t); }
    for (int i = 0; i + 1 < n; i++) if (q[i]) cq_theta(&q[i + 1], c);
    for (int i = 0; i < n; i++) s = 2 * s + cq_measure(q[i]);
    return s;
}""")
        sp = spec("subst", "int chain(int,double,double)", [("chain", ["int", "double", "double"])])
        sites = {k: v for k, v in oracle.site_callees(o1).items() if v.startswith("cq_theta_")}
        (first, second) = sorted(sites)
        args = [i32(4), HALF, f64(0.25)]
        k0, k1 = f"{first[0]}:{first[1]}", f"{second[0]}:{second[1]}"
        cases = [
            ({}, "0x0", []),
            ({k0: "0x1"}, "0xf", ["0x1"] * 4 + ["0x1"] * 3),
            ({k0: ["0x1", "0x0"]}, "0xa", ["0x1", "0x0", "0x1", "0x0", "0x0", "0x0"]),   # second: identity
            ({k0: ["0x1", "0x0", "0x0", "0x0"], k1: ["0x0"]}, "0x8", ["0x1", "0x0", "0x0", "0x0", "0x0"]),
            ({k0: "0x1", k1: ["0x1", "0x0"]}, "0xd", ["0x1"] * 4 + ["0x1", "0x0"]),   # q = 1 1 0 1
        ]
        runs = oracle.run_samples(o1, sp, [{"call": 0, "args": args, **({"subst": sub} if sub else {})}
                                           for sub, _, _ in cases])
        for (sub, ret, regs), r in zip(cases, runs):
            self.assertFalse(r.failed, (sub, r.reason))
            th = [e["reg"] for e in r.events if e["ev"] == "site" and e["kind"] == "theta"]
            if sub:
                self.assertEqual(th, regs, sub)
            self.assertEqual(next(e["v"] for e in r.events if e["ev"] == "ret"), ret, sub)


class Outcomes(unittest.TestCase):
    def test_terminations(self):
        o1 = compile_c("term", """
#include <stdlib.h>
#include <signal.h>
int abort_q(int x0, double t, int k) { int x = x0; cq_theta(&x, t); if (x == k) abort(); return cq_measure(x); }
int trap_q(int x0, double t, int k) { int x = x0; cq_theta(&x, t); if (x == k) __builtin_trap(); return x; }
int raise_q(int x0, double t, int k) { int x = x0; cq_theta(&x, t); if (x == k) raise(SIGABRT); return x; }
/* cq-rjagm (owner Q3): a runaway loop that does not allocate (no memory access: no shadow node per trip); the constant
   controlling expression keeps it from being assumed to terminate (no mustprogress). */
int spin_q(unsigned x0, double t, unsigned c) { unsigned x = x0; cq_theta(&x, t); for (;;) { if (c == 0) break; c += 2; }
    return x + c; }
""")
        sp = spec("term", "int abort_q(int,double,int);int trap_q(int,double,int);int raise_q(int,double,int);"
                  "int spin_q(unsigned,double,unsigned)",
                  [("abort_q", ["int", "double", "int"]), ("trap_q", ["int", "double", "int"]),
                   ("raise_q", ["int", "double", "int"]), ("spin_q", ["unsigned", "double", "unsigned"])])
        rs = oracle.run_samples(o1, sp, [
            {"call": 0, "args": [i32(2), HALF, i32(2)]}, {"call": 0, "args": [i32(1), HALF, i32(2)]},
            {"call": 1, "args": [i32(2), HALF, i32(2)]}, {"call": 2, "args": [i32(2), HALF, i32(2)]},
            {"call": 3, "args": [i32(0), HALF, i32(1)]}, {"call": 3, "args": [i32(0), HALF, i32(2**32 - 4)]}],
            timeout_ms=5000, tripcap=100000)
        self.assertEqual([(r.outcome, r.failed) for r in rs],
                         [("noreturn:abort", False), ("ret", False), ("noreturn:llvm.trap", False),
                          ("ret", False), ("", True), ("ret", False)])   # raise with no handler: the effect entry, it returns (cq-njo63)
        # a classical loop is never cut at K: it runs to the end (here, to the trip cap)
        self.assertIn("nonterminating", rs[4].reason)
        self.assertEqual(rs[5].loops, [])
        with self.assertRaises(oracle.OracleError):
            oracle.trace_sample(o1, sp, {"call": 3, "args": [i32(0), HALF, i32(1)]})
        rr = oracle.run_sample(o1, sp, {"call": 3, "args": [i32(0), HALF, i32(1)]})
        self.assertEqual(len(rr.violations), 1)
        self.assertEqual(rr.violations[0]["what"], "c_oracle")
        self.assertIsNone(rr.violations[0]["h"])
        self.assertIn("nonterminating", rr.violations[0]["msg"])
        self.assertEqual(rr.outputs["ret"], [])
        rr = oracle.run_sample(o1, sp, {"call": 0, "args": [i32(2), HALF, i32(2)]})
        # exit_status: minus the signal of an abort (8a2207256, d34793c45 cq-yd85w); q2, hsread: rulings Q2 / cq-dbtpi
        self.assertEqual(_no_mem(rr.outputs), {"ret": [], "end": "noreturn:abort", "loops": [], "stdout": "", "effects": [],
                                                 "q2": [], "hsread": [], "exit_status": -6, "entered": ["abort_q"]})
        self.assertEqual(rr.violations, [])

    def test_no_wall_clock_outcome(self):
        # cq-sqn6: nontermination is the trip-cap step budget, never a clock. A runaway sample ends at
        # the cap with the same result whatever timeout_ms is (here far below the run's wall time), and
        # the hang guard, reached only past the budget, is an internal error, never a sample outcome.
        o1 = compile_c("spin", r"""
volatile int sink;
int spin_q(unsigned x0, double t, unsigned c) { unsigned x = x0; cq_theta(&x, t); while (c != 0) { c += 2; sink++; }
    return x + c; }
""")
        sp = spec("spin", "int spin_q(unsigned,double,unsigned)", [("spin_q", ["unsigned", "double", "unsigned"])])
        smp = [{"call": 0, "args": [i32(0), HALF, i32(1)]}, {"call": 0, "args": [i32(0), HALF, i32(0)]}]
        want = None
        for to in (50, 2000):
            rs = oracle.run_samples(o1, sp, smp * 3, timeout_ms=to, tripcap=20000)
            got = [(r.outcome, r.failed, r.reason, r.notes, r.events) for r in rs]
            self.assertEqual([(g[0], g[1]) for g in got], [("", True), ("ret", False)] * 3, to)
            self.assertIn("nonterminating", rs[0].reason)
            want = want or got
            self.assertEqual(got, want, to)
        with self.assertRaisesRegex(oracle.OracleError, "hang guard"):
            oracle.run_samples(o1, sp, smp, timeout_ms=100, tripcap=10 ** 15)


KSRC = r"""
volatile int sink;
/* a quantum-exit loop (guarded, tested at the latch) with a phase in its body */
int halve_q(unsigned x0, double t, double p) {
    unsigned x = x0; int n = 0;
    cq_theta(&x, t);
    while (x > 1) { cq_phi(p); x >>= 1; n++; sink++; }
    return cq_measure(n);
}
/* never exits for an even x0 */
int stuck_q(unsigned x0, double t) { unsigned x = x0; cq_theta(&x, t); while (x != 1) { x = x * 3 + 2; sink++; } return x; }
/* tested at its header (no guard): a trip is test then body */
int header_q(unsigned x0, double t) {
    unsigned x = x0; int n = 0;
    cq_theta(&x, t);
    for (;;) { if (x == 0) break; x &= x - 1; n++; sink++; }
    return cq_measure(n);
}
/* classical bound with a quantum exit (rule 14: no cutoff; the shape of example 26) */
int scan_q(unsigned x0, double t, int c) {
    int x = x0; int i; cq_theta(&x, t);
    for (i = 0; i < c; i++) { if (x == i + 7) break; }
    return cq_measure(i);
}
/* a classical loop in a quantum function */
int count_q(unsigned x0, double t, int c) {
    unsigned x = x0; int s = 0; cq_theta(&x, t);
    for (int i = 0; i < c; i++) { s += i; sink++; }
    return cq_measure(x + s);
}
/* a quantum-exit loop entered once per trip of a classical loop */
int nest_q(unsigned x0, double t, int c) {
    unsigned x = x0; int s = 0; cq_theta(&x, t);
    for (int i = 0; i < c; i++) { unsigned y = x << i; while (y > 1) { y >>= 1; s++; sink++; } sink++; }
    return cq_measure(s);
}
/* one function called classically and quantumly */
__attribute__((noinline)) static int steps(unsigned x) {
    int n = 0; while (x > 1) { x = (x & 1) ? 3 * x + 1 : x / 2; n++; sink++; } return n;
}
int both_q(unsigned x0, double t, unsigned c) { unsigned x = x0; int a = steps(c); cq_theta(&x, t); return a + cq_measure(steps(x)); }
/* quantum-depth recursion, entered from outside its cycle */
__attribute__((noinline)) static int chain(int n, int a) { if (n <= 0) return a; return a - chain(n - 1, a + 1); }
int rec_q(int n0, double t, int a) { int n = n0; cq_theta(&n, t); return cq_measure(chain(n, a)); }
/* quantum-depth recursion entered by the driver's own call */
int selfrec_q(int n, double t, int d) { if (d) cq_theta(&n, t); if (n <= 0) return 0; return n - selfrec_q(n - 1, t, 0); }
/* CQ_K(f, k) */
CQ_K(kq2, 2)
int kq2(unsigned x0, double t) { unsigned x = x0; int n = 0; cq_theta(&x, t); while (x > 1) { x >>= 1; n++; sink++; } return cq_measure(n); }
"""


class OutputValues(unittest.TestCase):
    """Owner ruling 2026-11-12 (the reference takes every value the program reads from the same musl source the circuit
    lifts): cq-jp8qu, the %n stores of the printf family are musl's counts (the host's printf writes its own, macOS "0x0"
    for a null %p where musl writes "0"; vdprintf is the stand-in on the C side and writes none); cq-xwv7r, vprintf leaves
    the caller's va_list where musl's copy leaves it."""

    # cq-025xt (owner ruling 2026-11-13): musl's values only where rule 16 makes the call an effect entry; cq_theta makes
    # the module a lowered one, in which these calls are entries (stream calls with a pointer argument)
    PCTN = """
#include <stdio.h>
#include <stdarg.h>
static int vp(const char *f, ...) { va_list ap; va_start(ap, f); vprintf(f, ap); int nx = va_arg(ap, int); va_end(ap);
    return nx; }
static void vd(const char *f, ...) { va_list ap; va_start(ap, f); vdprintf(1, f, ap); va_end(ap); }
int pctn(int k) {
    THETA
    int a = -1, b = -1, c = -1, d = -1;
    printf("%p%d%n\\n", (void *)0, k, &a);            /* result unused: the count for %n alone */
    int r = printf("%p%c%n|\\n", (void *)0, 'x', &b); /* result read */
    vd("%d%n\\n", k, &c);                             /* vdprintf: the stand-in on the C side (dprintf: cq-i17u) */
    int x = vp("%p%d%n\\n", (void *)0, k, &d, 77);    /* vprintf: %n, then the caller's list from its start */
    return (a & 15) | (b & 15) << 4 | (c & 15) << 8 | (d & 15) << 12 | (r & 15) << 16 | (x & 255) << 20;
}
"""

    def test_percent_n_and_va_list(self):
        o1 = compile_c("pctn", self.PCTN.replace("THETA", "cq_theta(&k, 0.0);"))
        sp = spec("pctn", "int pctn(int)", [("pctn", ["int"])])
        # musl: a "02" 2, b "0x" 2, c "2" 1, d "02" 2, r "0x|\\n" 4, x the first variadic (a null pointer) 0
        self.assertEqual(rets(o1, sp, [{"call": 0, "args": [i32(2)]}]), ["0x42122"])

    def test_identity_module_is_the_hosts(self):
        # cq-025xt: no cq_* call, the pass's identity (CR §0): every result is the host's own, no substitution. macOS:
        # a "0x02" 4, b "0x0x" 4, c the stand-in's none (-1), d "0x02" 4, r "0x0x|\\n" 6, x the host's advanced list 77
        o1 = compile_c("pctnh", self.PCTN.replace("THETA", "").replace("pctn", "pctnh"))
        sp = spec("pctnh", "int pctnh(int)", [("pctnh", ["int"])])
        self.assertEqual(rets(o1, sp, [{"call": 0, "args": [i32(2)]}]), ["0x4d64f44"])


class EffectValues(unittest.TestCase):
    """Owner rulings 2026-11-12 cq-dbtpi and cq-silnj: the C program reads musl's success values of the C library effect
    entries that are no input call, never the stand-in's hash; and signal's validity set is the ruling's (1 <= sig <= 64,
    none of 9, 19, 32, 33, 34), never macOS's."""

    def test_success_values(self):
        o1 = compile_c("effvals", """
#include <stdio.h>
#include <signal.h>
#include <unistd.h>
int effvals(int w, int t, int s) {
    char buf[64];
    FILE *f = (FILE *)buf;           /* the stand-in reads no FILE */
    fpos_t pos = 0;
    int r = 0, k = 0;
#define B(x) (r |= ((x) != 0) << k++)
    B(fclose(f)); B(remove("cq_no_such_file")); B(rename("cq_no_a", "cq_no_b")); B(fsetpos(f, &pos)); B(close(-7));
    B(fflush(f));
    B(fseek(f, 3, w)); B(fseek(f, 3, w + 3)); B(setvbuf(f, 0, t, 0)); B(setvbuf(f, 0, t + 3, 0));
    B(raise(s)); B(raise(s + 65)); B(raise(-1));
    return r | (fseek(f, 0, w + 3) == -1) << 16 | (setvbuf(f, 0, -1, 0) == -1) << 17;
}
""")
        sp = spec("effvals", "int effvals(int, int, int)", [("effvals", ["int", "int", "int"])])
        # 0 everywhere but fseek's and setvbuf's invalid whence and type and raise of 65 and -1: bits 7, 9, 11, 12
        self.assertEqual(rets(o1, sp, [{"call": 0, "args": [i32(1), i32(2), i32(40)]},
                                       {"call": 0, "args": [i32(0), i32(0), i32(0)]}]), ["0x31a80", "0x31a80"])

    def test_write_fseeko(self):
        # CR rule 16 (K1's list): write's result is its count (musl write.c), fseeko's is fseek's (fseek.c __fseeko)
        o1 = compile_c("wrfso", """
#include <stdio.h>
#include <unistd.h>
int wrfso(int w, int n) {
    char buf[64];
    FILE *f = (FILE *)buf;
    long c = write(-5, "abcdefgh", (size_t)n);
    return (int)c | fseeko(f, 3, w) << 8 | fseeko(f, 3, w + 3) << 16;
}
""")
        sp = spec("wrfso", "int wrfso(int, int)", [("wrfso", ["int", "int"])])
        # count 7, fseeko 0 for a whence of 1, -1 for 4
        self.assertEqual(rets(o1, sp, [{"call": 0, "args": [i32(1), i32(7)]}]), [i32(7 | 0xffff0000)])

    def test_signal_validity(self):
        o1 = compile_c("sigvalid", """
#include <signal.h>
#include <errno.h>
static int my_errno, hit;
int *__errno_location(void) { return &my_errno; }
static void h(int s) { hit = s; }
int sigvalid(int s) {
    my_errno = 0, hit = 0;
    void (*p)(int) = signal(s, h);
    int e = my_errno;
    void (*q)(int) = signal(s, h);
    int r = raise(s);
    return (p == SIG_ERR) | (p == SIG_DFL) << 1 | (q == h) << 2 | (e == EINVAL) << 3 | (hit == s) << 4 | (r == 0) << 5
           | (r == -1) << 6;
}
""")
        sp = spec("sigvalid", "int sigvalid(int)", [("sigvalid", ["int"])])
        # 19 (macOS SIGCONT), 9, 32, 0: invalid, EINVAL, nothing registered, raise's complement 0 (0: hit == s); 65: -1;
        # 17 (macOS SIGSTOP), 40 (no macOS signal), 30: valid, registered, raise runs h and returns 0
        ss = [19, 9, 32, 0, 65, 17, 40, 30]
        self.assertEqual(rets(o1, sp, [{"call": 0, "args": [i32(x)]} for x in ss]),
                         ["0x29", "0x29", "0x29", "0x39", "0x49", "0x36", "0x36", "0x36"])


    def test_signal_errno_of_a_dropped_body(self):
        # cq-silnj: a module whose own signal body the oracle drops (rule 16: the host's, cq-du1gw) and whose internal
        # __errno_location only that body called keeps __errno_location and its cell, as the lowered module does (the
        # pass's EINVAL store for a number that is not a valid constant): the cell is a named output, EINVAL where invalid
        # IR: clang -O1 folds a C __errno_location away (its result is the cell's constant address)
        o1 = TMP / "sigerrno.O1.ll"
        o1.write_text("""target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"
@err_cell = global i32 0, align 4
define internal ptr @__errno_location() noinline {
  ret ptr @err_cell
}
define ptr @signal(i32 %s, ptr %h) noinline {
  %z = icmp eq i32 %s, 0
  br i1 %z, label %a, label %b
a:
  %p = call ptr @__errno_location()
  store i32 99, ptr %p, align 4
  ret ptr inttoptr (i64 -1 to ptr)
b:
  ret ptr null
}
define i32 @sigerrno(i32 %s) {
  %r = call ptr @signal(i32 %s, ptr null)
  %c = icmp eq ptr %r, inttoptr (i64 -1 to ptr)
  %v = zext i1 %c to i32
  ret i32 %v
}
""")
        sp = spec("sigerrno", "int sigerrno(int)", [("sigerrno", ["int"])])
        got = []
        for x in (0, 19, 5):
            rr = oracle.run_sample(o1, sp, {"call": 0, "args": [i32(x)]})
            got.append((rr.outputs["ret"][0]["v"]["v"],
                        [(m["name"], int(m["v"], 16)) for m in rr.outputs["mem"] if "err_cell" in m["name"]]))
        self.assertEqual(got, [("0x1", [("err_cell", 22)]), ("0x1", [("err_cell", 22)]), ("0x0", [("err_cell", 0)])])


    def test_mutex_noops(self):
        # cq-dbtpi: rule 24's mutex calls, musl's internal __pthread_mutex_* among them, are no-ops returning 0, no effect
        o1 = compile_c("mtxnoop", """
#include <pthread.h>
int __pthread_mutex_lock(void *), __pthread_mutex_trylock(void *), __pthread_mutex_timedlock(void *, const void *),
    __pthread_mutex_unlock(void *);
int mtxnoop(int k) {
    cq_theta(&k, 0.0);                /* cq-025xt: a lowered module (rule 24 collapses its mutex calls) */
    char m[64] = {0};                 /* no mutex the host made */
    int r = __pthread_mutex_lock(m) | __pthread_mutex_trylock(m) << 1 | __pthread_mutex_timedlock(m, 0) << 2
            | __pthread_mutex_unlock(m) << 3;
    r |= (pthread_mutex_lock((pthread_mutex_t *)m) != 0) << 4 | (pthread_mutex_unlock((pthread_mutex_t *)m) != 0) << 5;
    return r + k;
}
""")
        sp = spec("mtxnoop", "int mtxnoop(int)", [("mtxnoop", ["int"])])
        rr = oracle.run_sample(o1, sp, {"call": 0, "args": [i32(0)]})
        self.assertEqual((rr.outputs["ret"][0]["v"]["v"], rr.outputs["effects"]), ("0x0", []))


    def test_signal_errno_darwin(self):
        # owner ruling 2026-11-12 (signal's EINVAL store): a Darwin-built program reads errno through __error(); after an
        # invalid signal it reads EINVAL there, after a valid one what it wrote
        o1 = compile_c("sigerrdw", """
#include <signal.h>
#include <errno.h>
static void h(int s) { (void)s; }
int sigerrdw(int s) {
    errno = 7;
    void (*r)(int) = signal(s, h);
    return (r == SIG_ERR) | errno << 4;
}
""")
        self.assertIn("@__error(", o1.read_text())
        sp = spec("sigerrdw", "int sigerrdw(int)", [("sigerrdw", ["int"])])
        self.assertEqual(rets(o1, sp, [{"call": 0, "args": [i32(x)]} for x in (19, 0, 5)]),
                         ["0x161", "0x161", "0x70"])
        # an errno accessor's call is no host effect (fx_call.h): none logged
        self.assertEqual(oracle.run_sample(o1, sp, {"call": 0, "args": [i32(19)]}).outputs["effects"], [])

    def test_signal_errno_both_accessors(self):
        # the ruling's rule with both accessors: through each one the module calls, __errno_location first; neither
        # called: __errno_location alone
        def mod(call_error):
            return ("""target datalayout = "e-m:o-p270:32:32-p271:32:32-p272:64:64-i64:64-i128:128-f80:128-n8:16:32:64-S128"
target triple = "x86_64-apple-macosx16.0.0"
@cell = global i32 0, align 4
define ptr @__errno_location() noinline {
  ret ptr @cell
}
declare ptr @__error()
declare ptr @signal(i32, ptr)
define i32 @both(i32 %s) {
  %r = call ptr @signal(i32 %s, ptr null)
  %a = load i32, ptr @cell, align 4
""" + ("""  %p = call ptr @__error()
  %b = load i32, ptr %p, align 4
""" if call_error else "  %b = add i32 0, 0\n") + """  %s1 = shl i32 %b, 8
  %v = or i32 %a, %s1
  ret i32 %v
}
""")
        sp = spec("both", "int both(int)", [("both", ["int"])])
        got = []
        for call_error in (True, False):
            o1 = TMP / f"both{int(call_error)}.O1.ll"
            o1.write_text(mod(call_error))
            got += rets(o1, sp, [{"call": 0, "args": [i32(19)]}])
        # __errno_location is defined but never called: with __error called, the store goes through __error alone
        self.assertEqual(got, ["0x1600", "0x16"])


class Cutoff(unittest.TestCase):
    """CR §6 at eb8a11a (ruling cq-1di, bead cq-8ay): every quantum-exit loop and quantum-depth
    recursion stops after K trips; the cq-arch T2 records in outputs["loops"]."""

    @classmethod
    def setUpClass(cls):
        cls.o1 = compile_c("kcut", KSRC)
        fns = [("halve_q", ["unsigned", "double", "double"]), ("stuck_q", ["unsigned", "double"]),
               ("header_q", ["unsigned", "double"]), ("scan_q", ["unsigned", "double", "int"]),
               ("count_q", ["unsigned", "double", "int"]), ("nest_q", ["unsigned", "double", "int"]),
               ("both_q", ["unsigned", "double", "unsigned"]), ("rec_q", ["int", "double", "int"]),
               ("selfrec_q", ["int", "double", "int"]), ("kq2", ["unsigned", "double"])]
        cls.sp = spec("kcut", ";".join(f"int {f}({','.join(ts)})" for f, ts in fns), fns)
        cls.call = {f: i for i, (f, _) in enumerate(fns)}
        text = cls.o1.read_text()
        cls.text = text

    def run1(self, fn, *args, **kw):
        return oracle.run_samples(self.o1, self.sp, [{"call": self.call[fn], "args": list(args)}], **kw)[0]

    def rr(self, fn, *args):
        return oracle.run_sample(self.o1, self.sp, {"call": self.call[fn], "args": list(args)})

    def loop_id(self, fn):
        ids = {e["loop"] for x in range(2, 9) for e in self.run1(fn, i32(x), HALF, *([HALF] if fn == "halve_q" else [])).events
               if e["ev"] == "trip"}
        self.assertEqual(len(ids), 1, ids)
        return ids.pop()

    def test_at_most_k_trips_unchanged(self):
        lid = self.loop_id("halve_q")
        for x, n in [(0, 0), (1, 0), (2, 1), (4, 2), (8, 3), (31, 4)]:
            r = self.run1("halve_q", i32(x), HALF, HALF)
            self.assertFalse(r.failed, r.reason)
            self.assertEqual(r.outcome, "ret")
            self.assertEqual([e["n"] for e in r.events if e["ev"] == "trip"], [n])
            self.assertEqual(sum(1 for e in r.events if e.get("kind") == "phi"), n)
            self.assertEqual(r.events[-1], {"ev": "ret", "v": hex(n)})
            self.assertEqual(r.loops, [{"loop": lid, "act": 0, "n": n, "capped": False}])
        rr = self.rr("halve_q", i32(31), HALF, HALF)
        self.assertEqual(rr.outputs["ret"], [{"call": 0, "fn": "halve_q", "v": {"w": "i32", "v": "0x4"}}])
        self.assertEqual(rr.violations, [])

    def test_more_than_k_trips_capped(self):
        lid = self.loop_id("halve_q")
        for x in (32, 1000, 2**32 - 1):
            r = self.run1("halve_q", i32(x), HALF, HALF)
            self.assertFalse(r.failed, r.reason)
            self.assertEqual(r.outcome, f"cap:{lid}")
            self.assertEqual([e for e in r.events if e["ev"] in ("trip", "ret")], [])   # no exit, no return
            # cut: the theta and the K phases of trips 1..K; nothing measured yet
            self.assertEqual(r.loops, [{"loop": lid, "act": 0, "n": 4, "capped": True, "cut": 5, "mcut": 0}])
            self.assertEqual(sum(1 for e in r.events if e.get("kind") == "phi"), 4)
        rr = self.rr("halve_q", i32(32), HALF, HALF)
        self.assertEqual(rr.violations, [])                 # a capped run is not a violation (T2.7)
        self.assertEqual(rr.outputs["ret"], [])
        self.assertEqual(rr.outputs["end"], f"cap:{lid}")
        self.assertEqual(len(rr.rotations), rr.outputs["loops"][0]["cut"])
        ev = oracle.trace_sample(self.o1, self.sp, {"call": 0, "args": [i32(32), HALF, HALF]})
        # the trace also holds the `enter` of the called function (compare._meas_extra): the sites are what is compared
        self.assertEqual([e["ev"] for e in ev if e["ev"] == "enter"], ["enter"])
        self.assertEqual([e["kind"] for e in ev if e["ev"] == "site"], ["theta"] + ["phi"] * 4)
        # each cq_phi reached with a quantum predicate in scope is marked phq before its site (cq-xidq, 963f6de73)
        self.assertEqual([e["ev"] for e in ev if e["ev"] not in ("enter", "site")], ["phq"] * 4)

    def test_nonterminating_capped(self):
        for x in (0, 2, 6):
            r = self.run1("stuck_q", i32(x), HALF, timeout_ms=3000, tripcap=1000)
            self.assertFalse(r.failed, r.reason)
            self.assertTrue(r.outcome.startswith("cap:stuck_q:%"), r.outcome)
            self.assertEqual([(l["n"], l["capped"]) for l in r.loops], [(4, True)])
        r = self.run1("stuck_q", i32(1), HALF)
        self.assertEqual((r.outcome, [(l["n"], l["capped"]) for l in r.loops]), ("ret", [(0, False)]))

    def test_header_tested(self):
        # T1.2: n counts the bodies; the header run that exits begins no trip. Cut after the K-th body
        # only when the next header test admits a (K+1)-th.
        for x, n in [(0, 0), (1, 1), (7, 3), (0xF, 4)]:
            r = self.run1("header_q", i32(x), HALF)
            self.assertEqual((r.outcome, [(l["n"], l["capped"]) for l in r.loops]), ("ret", [(n, False)]), x)
        for x in (0x1F, 0xFF):
            r = self.run1("header_q", i32(x), HALF)
            self.assertTrue(r.outcome.startswith("cap:"), (x, r.outcome))
            self.assertEqual([(l["n"], l["capped"], l["cut"], l["mcut"]) for l in r.loops], [(4, True, 1, 0)])

    def test_classical_loops_run_to_completion(self):
        for fn, x, c, want in [("scan_q", 0, 20, 20), ("scan_q", 16, 50, 9), ("count_q", 3, 100, 3 + 4950)]:
            r = self.run1(fn, i32(x), HALF, i32(c))
            self.assertEqual(r.outcome, "ret", (fn, r.reason))
            self.assertEqual(r.events[-1]["v"], hex(want))
            self.assertEqual(r.loops, [], fn)

    def test_nested_activations(self):
        # inner loop: x << i halved to 1; x = 1 gives i trips on outer trip i
        r = self.run1("nest_q", i32(1), HALF, i32(4))
        self.assertEqual(r.outcome, "ret")
        lid = r.loops[0]["loop"]
        # an activation's identity is the call path leading to it hashed with its how-many-th there, the same on every
        # sample that reaches it (cqo_rt.c next_act, cq-rdsdj); nest_q's loop is entered from the driver's call: path 0
        act = lambda i: ((i * 0x9E3779B97F4A7C15) & (2**64 - 1)) >> 1
        self.assertEqual(r.loops, [{"loop": lid, "act": act(i), "n": i, "capped": False} for i in range(4)])
        self.assertEqual(r.events[-1]["v"], hex(0 + 1 + 2 + 3))
        r = self.run1("nest_q", i32(1), HALF, i32(9))
        self.assertEqual(r.outcome, f"cap:{lid}")
        self.assertEqual([(l["act"], l["n"], l["capped"]) for l in r.loops],
                         [(act(0), 0, False), (act(1), 1, False), (act(2), 2, False), (act(3), 3, False),
                          (act(4), 4, False), (act(5), 4, True)])

    def test_classical_and_quantum_call_of_one_function(self):
        # steps(27) = 111 trips on the classical call: never cut; steps(x) on the quantum call is.
        r = self.run1("both_q", i32(16), HALF, i32(27))
        self.assertEqual(r.outcome, "ret", r.reason)
        self.assertEqual(r.events[-1]["v"], hex(111 + 4))
        self.assertEqual([(l["n"], l["capped"]) for l in r.loops], [(4, False)])
        r = self.run1("both_q", i32(3), HALF, i32(27))
        self.assertTrue(r.outcome.startswith("cap:steps:%"), r.outcome)
        self.assertEqual([(l["n"], l["capped"]) for l in r.loops], [(4, True)])
        self.assertIn("steps", next(e["loop"] for e in r.events if e["ev"] == "trip"))  # the classical one ran

    def test_quantum_depth_recursion(self):
        # the recursion's activation is named by the call path to it (a hash, cqo_rt.c next_act): the same on every
        # sample that reaches it, whatever n is
        act = self.run1("rec_q", i32(1), HALF, i32(10)).loops[0]["act"]
        for n in (-3, 0, 1, 4):
            r = self.run1("rec_q", i32(n), HALF, i32(10))
            self.assertEqual(r.outcome, "ret", r.reason)
            self.assertEqual(r.loops, [{"loop": "chain:recursion", "act": act, "n": max(n, 0), "capped": False}])
        self.assertEqual(self.run1("rec_q", i32(4), HALF, i32(10)).events[-1]["v"],
                         hex(10 - (11 - (12 - (13 - 14)))))
        for n in (5, 1000):
            r = self.run1("rec_q", i32(n), HALF, i32(10))
            self.assertEqual(r.outcome, "cap:chain:recursion", r.reason)
            self.assertEqual(r.loops, [{"loop": "chain:recursion", "act": act, "n": 4, "capped": True,
                                        "cut": 1, "mcut": 0}])
        for n, capped in [(0, False), (3, False), (4, False), (6, True)]:
            r = self.run1("selfrec_q", i32(n), HALF, i32(1))
            self.assertEqual([(l["loop"], l["n"], l["capped"]) for l in r.loops],
                             [("selfrec_q:recursion", 4 if capped else n, capped)], (n, r.outcome, r.reason))
            self.assertEqual(r.outcome, "cap:selfrec_q:recursion" if capped else "ret")

    def test_k_resolution(self):
        # CQ_K(kq2, 2) beats the global flag and the default; a per-function flag beats CQ_K.
        caps = lambda r: [(l["n"], l["capped"]) for l in r.loops]
        self.assertEqual(caps(self.run1("kq2", i32(4), HALF)), [(2, False)])
        self.assertEqual(caps(self.run1("kq2", i32(8), HALF)), [(2, True)])
        self.assertEqual(caps(self.run1("kq2", i32(8), HALF, k_default=6)), [(2, True)])
        self.assertEqual(caps(self.run1("kq2", i32(8), HALF, k={"kq2": 3})), [(3, False)])
        self.assertEqual(caps(self.run1("kq2", i32(16), HALF, k={"kq2": 3})), [(3, True)])
        self.assertEqual(caps(self.run1("halve_q", i32(64), HALF, HALF, k_default=6)), [(6, False)])
        self.assertEqual(caps(self.run1("halve_q", i32(128), HALF, HALF, k_default=6)), [(6, True)])
        self.assertEqual(caps(self.run1("halve_q", i32(128), HALF, HALF, k={"kq2": 9}, k_default=6)), [(6, True)])


class HostOutput(unittest.TestCase):
    """cq-e4jk: the program's stdout per sample (unbuffered: kept up to an abort or a fatal raise, and
    not carried into the next sample) and its host-effect calls, in SampleRun.stdout/effects and side
    'c' outputs["stdout"]/["effects"], never in the events."""

    def test_stdout_and_effects(self):
        o1 = compile_c("hostout", r"""
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
int out_q(int x, int k) {
    printf("x=%d\n", x);
    if (x > k) remove("/nonexistent/cq_e4jk");
    if (x == 7) raise(SIGABRT);
    if (x == 8) abort();
    return x;
}
""")
        sp = spec("hostout", "int out_q(int,int)", [("out_q", ["int", "int"])])
        smp = [{"call": 0, "args": [i32(x), i32(3)]} for x in (1, 5, 7, 8, 2)]
        runs = oracle.run_samples(o1, sp, smp)
        self.assertEqual([r.stdout for r in runs], ["x=1\n", "x=5\n", "x=7\n", "x=8\n", "x=2\n"])
        # rulings Q8: remove is the stand-in: its pointer and the string it reads; raise with no registered handler is the
        # effect entry raise and returns (cq-njo63), so x == 7 runs on to its return
        rm = ("remove", "/nonexistent/cq_e4jk")
        short = lambda r: [(e["name"], e["args"][0]["cap"]) if e["name"] == "remove" else (e["name"], e["args"]) for e in r.effects]
        self.assertEqual([short(r) for r in runs],
                         [[], [rm], [rm, ("raise", [{"w": "i32", "v": "0x6"}])], [rm], []])
        self.assertEqual([r.outcome for r in runs], ["ret", "ret", "ret", "noreturn:abort", "ret"])
        for r in runs:
            self.assertFalse(any(e["ev"] in ("stdout", "effect") for e in r.events), r.events)
        rr = oracle.run_result(runs[1], sp, o1)
        self.assertEqual((rr.outputs["stdout"], rr.outputs["effects"][0]["args"][0]["cap"]), ("x=5\n", rm[1]))


class DiskCaps(unittest.TestCase):
    """cq-3fjt: a batch whose trace would pass $CQO_TRACE_MAX bytes is an OracleError (an internal
    error of the checker, never a sample outcome), not GBs on disk; a batch under it is unaffected."""

    def test_trace_cap(self):
        import os
        old = {k: os.environ.get(k) for k in ("CQO_TRACE_MAX", "CQE_CACHE")}
        with tempfile.TemporaryDirectory() as cache:
            os.environ["CQE_CACHE"] = cache
            os.environ["CQO_TRACE_MAX"] = "200000"
            try:
                o1 = compile_c("diskcap", r"""
int rot_q(int x0, double t, int n) { int x = x0; for (int i = 0; i < n; ++i) cq_theta(&x, t); return cq_measure(x); }
""")
                sp = spec("diskcap", "int rot_q(int,double,int)", [("rot_q", ["int", "double", "int"])])
                rs = oracle.run_samples(o1, sp, [{"call": 0, "args": [i32(1), HALF, i32(3)]}], tripcap=10 ** 7)
                self.assertEqual([(r.outcome, r.failed) for r in rs], [("ret", False)])
                self.assertEqual(sum(e.get("kind") == "theta" for e in rs[0].events), 3)
                with self.assertRaisesRegex(oracle.OracleError, "cq-3fjt"):
                    oracle.run_samples(o1, sp, [{"call": 0, "args": [i32(1), HALF, i32(10 ** 6)]}], tripcap=10 ** 7)
            finally:   # the runner of this program keeps the cap: no other test runs it
                for k, v in old.items():
                    if v is None:
                        os.environ.pop(k, None)
                    else:
                        os.environ[k] = v


class WideUIToF80(unittest.TestCase):
    """CR §2 (owner ruling cq-cqcj): uitofp from more than 128 bits to f80 is never negative (LLVM 19's
    ExpandLargeFpConvert sets the sign from the top bit; the oracle clears it)."""

    def test_top_bit(self):
        o1 = compile_c("wideu80", """
long double wide(unsigned x, unsigned y) {
    unsigned _BitInt(129) v = ((unsigned _BitInt(129))x << 128) | y;
    return (long double)v; }
""")
        sp = spec("wideu80", "long double wide(unsigned,unsigned)", [("wide", ["unsigned", "unsigned"])])
        got = rets(o1, sp, [{"call": 0, "args": [i32(1), i32(0)]}, {"call": 0, "args": [i32(1), i32(3)]},
                            {"call": 0, "args": [i32(0), i32(5)]}])
        self.assertEqual(got, [f80(2.0**128), f80(2.0**128), f80(5.0)])


class Collapse(unittest.TestCase):
    """CR rule 2, owner ruling cq-r6bc (bead cq-y1ll): a cq_measure counts as a gate only when its operand
    is not classical by the data-flow collapse (computed only from measured rails and classical values,
    before or after the measurement); otherwise the site logs kind "read" and nothing is measured."""

    def test_measure_counting(self):
        o1 = compile_c("collapse", """
#include <fenv.h>
int after(int x0, double t) { int x = x0; cq_theta(&x, t); int m = cq_measure(x); int y = x + 1; return m + cq_measure(y); }
int still_q(int x0, int z0, double t) {
    int x = x0, z = z0; cq_theta(&x, t); cq_theta(&z, t);
    int m = cq_measure(x); int y = x + z; return m + cq_measure(y); }
int before(int x0, double t, int c) { int x = x0; cq_theta(&x, t); int y = x * c + 3; int m = cq_measure(x); return m + cq_measure(y); }
int reread(int x0, double t) { int x = x0; cq_theta(&x, t); int a = cq_measure(x); return a + cq_measure(x); }
__attribute__((noinline)) static int rd(int v, int k) { int m = cq_measure(v); return m > k ? m : k; }
int in_callee(int x0, double t, int k, int c) { int x = x0; cq_theta(&x, t); int y = x + c; int m = rd(x, k); return m + cq_measure(y); }
int arm_q(int x0, int z0, double t, int k) {
    int x = x0, z = z0, m = 0; cq_theta(&x, t); cq_theta(&z, t);
    if (x > k) m = z;
    int mx = cq_measure(x); return mx + cq_measure(m); }
int arm_c(int x0, double t, int k, int c) {
    int x = x0, m = c; cq_theta(&x, t);
    if (x > k) m = c + 5;
    int mx = cq_measure(x); return mx + cq_measure(m); }
int rotated(int x0, double t, double u) { int x = x0; cq_theta(&x, t); int m = cq_measure(x); cq_theta(&x, u); return m + cq_measure(x); }
int stored(int x0, int z0, double t, int i) {
    int x = x0, z = z0, a[2]; cq_theta(&x, t); cq_theta(&z, t);
    a[0] = x + 1; a[1] = z; int m = cq_measure(x); return m + cq_measure(a[i & 1]); }
double fenv_tested(double x0, double th, double c, double k) {
    double x = x0; cq_theta(&x, th);
    fesetround(FE_UPWARD); feclearexcept(FE_INEXACT);
    double y = x * c;
    if (y > k) feraiseexcept(FE_INEXACT);
    int f = fetestexcept(FE_INEXACT);
    return cq_measure(y) + (double)cq_measure(f); }
""")
        sp = spec("collapse", "int after(int,double);int still_q(int,int,double);int before(int,double,int);"
                  "int reread(int,double);int in_callee(int,double,int,int);int arm_q(int,int,double,int);"
                  "int arm_c(int,double,int,int);int rotated(int,double,double);int stored(int,int,double,int);"
                  "double fenv_tested(double,double,double,double)",
                  [("after", ["int", "double"]), ("still_q", ["int", "int", "double"]),
                   ("before", ["int", "double", "int"]), ("reread", ["int", "double"]),
                   ("in_callee", ["int", "double", "int", "int"]), ("arm_q", ["int", "int", "double", "int"]),
                   ("arm_c", ["int", "double", "int", "int"]), ("rotated", ["int", "double", "double"]),
                   ("stored", ["int", "int", "double", "int"]),
                   ("fenv_tested", ["double", "double", "double", "double"])])
        S = lambda c, *a: {"call": c, "args": list(a)}
        cases = [  # (sample, gates, classical reads)
            (S(0, i32(5), HALF), 1, 1),
            (S(1, i32(5), i32(7), HALF), 2, 0),
            (S(2, i32(5), HALF, i32(3)), 1, 1),
            (S(3, i32(5), HALF), 1, 1),
            (S(4, i32(5), HALF, i32(2), i32(9)), 1, 1),
            (S(5, i32(5), i32(7), HALF, i32(2)), 2, 0),     # m = x > k ? z : 0, z never measured
            (S(5, i32(1), i32(7), HALF, i32(2)), 2, 0),     # the arm not run: still z's merge
            (S(6, i32(5), HALF, i32(2), i32(9)), 1, 1),     # m = x > k ? c + 5 : c: classical with x
            (S(6, i32(1), HALF, i32(2), i32(9)), 1, 1),
            (S(7, i32(5), HALF, HALF), 2, 0),               # rotated again: a new rail
            (S(8, i32(5), i32(7), HALF, i32(0)), 1, 1),     # a[0] = x + 1
            (S(8, i32(5), i32(7), HALF, i32(1)), 2, 0),     # a[1] = z
            (S(9, f64(1.5), HALF, f64(3.0), f64(4.0)), 1, 1),   # 65: f collapses with y
            (S(9, f64(0.5), HALF, f64(3.0), f64(4.0)), 1, 1),
        ]
        for smp, gates, reads in cases:
            rr = oracle.run_sample(o1, sp, smp)
            self.assertEqual(rr.violations, [], smp)
            ev = oracle.trace_sample(o1, sp, smp)
            got = [e["kind"] for e in ev if e["ev"] == "site" and e["kind"] in ("measure", "read")]
            self.assertEqual((got.count("measure"), got.count("read")), (gates, reads), (smp, ev))
            self.assertEqual(len(rr.measured), gates, smp)
            self.assertFalse(any(r.get("kind") == "read" for r in rr.rotations), smp)

    def test_static_collapse(self):
        """CR rule 2, 406-408 (cq-ndtt, cq-g72r): collapse is static. A value measured on some classical paths only stays a
        rail after the join, also on the samples that measured it (a later cq_measure of what is computed from it is a
        measurement); measured on every path, it collapses. Measuring a classical merge measures the merge, not the
        incoming it chose (kq: t * 7 is a measurement on both paths)."""
        o1 = compile_c("static_collapse", """
int pm_join(int a, double t, int c) { int x = a; cq_theta(&x, t); int y = x + 7, r = 0;
    if (c) r = cq_measure(y); return r + cq_measure(y * 3); }
int both(int a, double t, int c) { int x = a; cq_theta(&x, t); int y = x + 7, r;
    if (c) r = cq_measure(y); else r = 2 * cq_measure(y); return r + cq_measure(y * 3); }
int kq(int a, double th, int c) { int x = a; cq_theta(&x, th); int t = x & 6, y;
    if (c) y = t; else y = x | 1; int r = cq_measure(y); return r + cq_measure(t * 7); }
int pm_ret(int a, double t, int c) { int x = a; cq_theta(&x, t); int y = 3 * x + 1;
    if (c) return cq_measure(y); int z = y ^ 5; return cq_measure(x) + cq_measure(z & 1); }
""")
        sp = spec("static_collapse", "int pm_join(int,double,int);int both(int,double,int);int kq(int,double,int);"
                  "int pm_ret(int,double,int)",
                  [("pm_join", ["int", "double", "int"]), ("both", ["int", "double", "int"]),
                   ("kq", ["int", "double", "int"]), ("pm_ret", ["int", "double", "int"])])
        S = lambda c, *a: {"call": c, "args": list(a)}
        for smp, gates, reads in [(S(0, i32(5), HALF, i32(1)), 2, 0), (S(0, i32(5), HALF, i32(0)), 1, 0),
                                  (S(1, i32(5), HALF, i32(1)), 1, 1), (S(1, i32(5), HALF, i32(0)), 1, 1),
                                  (S(2, i32(5), HALF, i32(1)), 2, 0), (S(2, i32(5), HALF, i32(0)), 2, 0),
                                  # measured on one path only: a reader after it on that path still collapses
                                  (S(3, i32(5), HALF, i32(0)), 1, 1), (S(3, i32(5), HALF, i32(1)), 1, 0)]:
            ev = oracle.trace_sample(o1, sp, smp)
            got = [e["kind"] for e in ev if e["ev"] == "site" and e["kind"] in ("measure", "read")]
            self.assertEqual((got.count("measure"), got.count("read")), (gates, reads), (smp, ev))

    def test_vector_lane(self):
        """cq-d1cd (CR rule 2: cq_measure of a value that never was a rail is that value): a vector is lowered lane by lane;
        a lane computed from classical lanes alone is no rail, so its cq_measure is a read."""
        o1 = compile_c("vec_lane", """
#include <fenv.h>
#pragma STDC FENV_ACCESS ON
typedef double v2 __attribute__((vector_size(16)));
double vec_op(double x0, double c, double th) { double x = x0; cq_theta(&x, th);
    v2 a = {x, c}; v2 b = {c, 3.0}; v2 r = a / b; return cq_measure(r[0]) + cq_measure(r[1]); }
double vec_q(double x0, double c, double th) { double x = x0; cq_theta(&x, th);
    v2 a = {x, c}; v2 b = {c, x}; v2 r = a / b; return cq_measure(r[0]) + cq_measure(r[1]); }
""")
        sp = spec("vec_lane", "double vec_op(double,double,double);double vec_q(double,double,double)",
                  [("vec_op", ["double", "double", "double"]), ("vec_q", ["double", "double", "double"])])
        S = lambda c, *a: {"call": c, "args": list(a)}
        for smp, gates, reads in [(S(0, f64(1.5), f64(2.0), HALF), 1, 1), (S(1, f64(1.5), f64(2.0), HALF), 2, 0)]:
            ev = oracle.trace_sample(o1, sp, smp)
            got = [e["kind"] for e in ev if e["ev"] == "site" and e["kind"] in ("measure", "read")]
            self.assertEqual((got.count("measure"), got.count("read")), (gates, reads), (smp, ev))

    def test_measure_in_a_loop_body(self):
        """Owner, cq-2z29a, cq-47f8h: a loop-carried value with a rail incoming is a rail, in every trip (owner 2026-11-15,
        cq-amtcn; CR rule 2 "Collapse is static": its quantum source is not measured on the loop's entry path), so each trip's
        cq_measure of it is a measurement (the pass measures a copy every trip), never a re-read of the earlier trip's outcome;
        a quantum condition no measurement fixes keeps it a rail too. The carried incoming is collapsed with the measured phi
        only under rule 2's static test (CR 406-408)."""
        o1 = compile_c("loopbody", """
int body(unsigned x0, double t) { unsigned v = x0; cq_theta(&v, t); int n = 0; while (v & 1) { n += cq_measure(v); v >>= 1; } return n; }
int qexit(unsigned x0, unsigned y0, double t) { unsigned x = x0, y = y0; cq_theta(&x, t); cq_theta(&y, t); int n = 0;
    while ((x & 1) && !(y & 1)) { n += cq_measure(x); x >>= 1; } return n; }
unsigned carried(unsigned x0, unsigned w0, double th, unsigned k) { unsigned x = x0, w = w0; cq_theta(&x, th); cq_theta(&w, th);
    unsigned v = x, m = 0; while (x > k) { m += cq_measure(v); v = w; x >>= 1; } return m; }
""")
        sp = spec("loopbody", "int body(unsigned,double);int qexit(unsigned,unsigned,double);"
                  "unsigned carried(unsigned,unsigned,double,unsigned)",
                  [("body", ["unsigned", "double"]), ("qexit", ["unsigned", "unsigned", "double"]),
                   ("carried", ["unsigned", "unsigned", "double", "unsigned"])])
        S = lambda c, *a: {"call": c, "args": list(a)}
        for smp, gates, reads in [(S(0, i32(1), HALF), 1, 0), (S(0, i32(3), HALF), 2, 0), (S(0, i32(7), HALF), 3, 0),
                                  (S(1, i32(1), i32(0), HALF), 1, 0), (S(1, i32(3), i32(0), HALF), 2, 0),
                                  (S(1, i32(7), i32(0), HALF), 3, 0),
                                  # rulings Q8 witness: trip 1 measures x0 through v's phi, but x0 is read unmeasured by x's
                                  # phi and the exit test, so it is not collapsed through the carried incoming (x stays a rail,
                                  # the exit test quantum); v, with that rail among its incomings, is a rail in every trip
                                  (S(2, i32(7), i32(9), HALF, i32(0)), 3, 0)]:
            ev = oracle.trace_sample(o1, sp, smp)
            got = [e["kind"] for e in ev if e["ev"] == "site" and e["kind"] in ("measure", "read")]
            self.assertEqual((got.count("measure"), got.count("read")), (gates, reads), (smp, ev))
        # the exit test of `carried` stays quantum after trip 1 measured x0 through v
        ev = oracle.trace_sample(o1, sp, S(2, i32(7), i32(9), HALF, i32(0)))
        self.assertTrue(any(e["ev"] == "skip" and e["q"] for e in ev), ev)


class ExitRead(unittest.TestCase):
    """Bead cq-4asj (CR rule 14 f981c89, taint's exitRead, cq-rmaf): a value of a loop whose exit is
    quantum read after the loop is the exit value, a rail selected by every trip's exit test, even
    where the value is classical in the loop (an affine induction): its cq_measure is a measurement,
    also once the last trip's x is measured (150); a second cq_measure of it is a read; returned from
    a tail-recursive count (09) likewise. After a loop with a classical exit it stays a read."""

    def test_exit_reads(self):
        o1 = compile_c("exit_read", """
int dowhile(int x0, double t, int a, int b, int c) {
    int x = x0, n = 0; cq_theta(&x, t);
    do { x = x * a + b; n++; } while (x > c);
    int mx = cq_measure(x); return mx + cq_measure(n); }
int twice(int x0, double t, int a, int b, int c) {
    int x = x0, n = 0; cq_theta(&x, t);
    do { x = x * a + b; n++; } while (x > c);
    int m = cq_measure(n); return m + cq_measure(n); }
static unsigned count(unsigned x, int n, unsigned k, unsigned a, unsigned b) {
    if (x > k) return count(x * a + b, n + 1, k, a, b); return n; }
int tail(int x0, double t, unsigned k, unsigned a, unsigned b) {
    unsigned x = x0; cq_theta(&x, t); return cq_measure(count(x, 0, k, a, b)); }
int bounded(int x0, double t, int m) {
    int x = x0, n = 0; cq_theta(&x, t);
    for (int i = 0; i < m; i++) { x += i; n += 2; }
    int mx = cq_measure(x); return mx + cq_measure(n); }
""")
        sp = spec("exit_read", "int dowhile(int,double,int,int,int);int twice(int,double,int,int,int);"
                  "int tail(int,double,unsigned,unsigned,unsigned);int bounded(int,double,int)",
                  [("dowhile", ["int", "double", "int", "int", "int"]),
                   ("twice", ["int", "double", "int", "int", "int"]),
                   ("tail", ["int", "double", "unsigned", "unsigned", "unsigned"]),
                   ("bounded", ["int", "double", "int"])])
        S = lambda c, *a: {"call": c, "args": list(a)}
        cases = [  # (sample, gates, classical reads)
            (S(0, i32(1), HALF, i32(2), i32(1), i32(5)), 2, 0),   # 150's failing sample: 2 trips
            (S(0, i32(0), HALF, i32(2), i32(1), i32(5)), 2, 0),   # 1 trip
            (S(1, i32(1), HALF, i32(2), i32(1), i32(5)), 1, 1),
            (S(2, i32(3), HALF, i32(0), i32(0), i32(0)), 1, 0),   # count's result: 1 trip
            (S(2, i32(0), HALF, i32(0), i32(0), i32(0)), 1, 0),   # no trip
            (S(3, i32(1), HALF, i32(3)), 1, 1),                   # classical exit: n is classical
        ]
        for smp, gates, reads in cases:
            rr = oracle.run_sample(o1, sp, smp)
            self.assertEqual(rr.violations, [], smp)
            ev = oracle.trace_sample(o1, sp, smp)
            got = [e["kind"] for e in ev if e["ev"] == "site" and e["kind"] in ("measure", "read")]
            self.assertEqual((got.count("measure"), got.count("read")), (gates, reads), (smp, ev))
            self.assertEqual(len(rr.measured), gates, smp)


class SameRail(unittest.TestCase):
    """Bead cq-425g (CR rule 2, ABI 1.3, owner ruling cq-r6bc): a second cq_measure of a value already
    measured is a classical read, also through a reload of the same cells (59, 120 at n = 1, rows = 1:
    q[0] and q[n - 1] are one rail) and through a lossless cast; a lossy cast measures only its own
    value. A slot taint holds as a rail whose cells hold a constant is measured (114 at n = 1), and a
    variadic actual read through the save areas is the actual (95, 109: never a false classical)."""

    def test_same_rail(self):
        o1 = compile_c("same_rail", """
#include <stdarg.h>
#include <stdbool.h>
int reload(const double *th, int n, double c) {
    bool q[n]; for (int i = 0; i < n; i++) q[i] = 0;
    for (int i = 0; i < n; i++) cq_theta(&q[i], th[i]);
    for (int i = 0; i + 1 < n; i++) if (q[i]) cq_theta(&q[i + 1], c);
    return cq_measure(q[0]) + cq_measure(q[n - 1]); }
int grid(const double *th, int rows, double c) {
    bool q[2][2] = {{0, 0}, {0, 0}};
    for (int i = 0; i < rows; i++) for (int j = 0; j < 2; j++) cq_theta(&q[i][j], th[2 * i + j]);
    for (int i = 0; i < rows; i++) if (q[i][0]) cq_theta(&q[i][1], c);
    if (q[0][1]) cq_theta(&q[rows - 1][1], c);
    return cq_measure(q[0][1]) + cq_measure(q[rows - 1][1]); }
int const_slot(int n, int k) {
    bool q[n]; for (int i = 0; i < n; i++) q[i] = (i >= n - k);
    for (int m = n; m >= 2; m--) if (q[m - 1]) cq_theta(&q[m - 2], 0.5);
    return cq_measure(q[0]); }
int lossy(int x0, double t) { int x = x0; cq_theta(&x, t); signed char c = (signed char)x; return cq_measure(c) + cq_measure(x); }
int widened(int x0, double t) { int x = x0; cq_theta(&x, t); long w = x; return (int)cq_measure(w) + cq_measure(x); }
__attribute__((noinline)) static int sum3(int n, ...) { va_list ap; va_start(ap, n); int s = 0;
    for (int i = 0; i < 3; i++) s += va_arg(ap, int); va_end(ap); return s + n; }
int va(int x0, double t, int a, int b) { int x = x0; cq_theta(&x, t); return cq_measure(sum3(1, a, x, b)); }
int r_live(int x0, double th, int n) {
    int x = x0; cq_theta(&x, th); int t = x + 1; cq_theta(&t, th); int s = t;
    for (int i = 0; i < n; i++) { s += x; cq_theta(&s, th); }
    return cq_measure(s) + cq_measure(t); }
int fs3(int q0, double th, unsigned i, unsigned j, unsigned k) {
    int a[4] = {0, 0, 0, 0}, b[4] = {0, 0, 0, 0}; int x = q0; cq_theta(&x, th);
    a[i & 3] = x; b[j & 3] = a[i & 3]; a[i & 3] = 0;
    int z = b[k & 3]; cq_theta(&z, th); b[k & 3] = z;
    return cq_measure(b[j & 3]) + cq_measure(x) * 5; }
int fs3b(int q0, double th, unsigned i, unsigned j, unsigned k) {
    int a[4] = {0, 0, 0, 0}, b[4] = {0, 0, 0, 0}; int x = q0; cq_theta(&x, th);
    a[i & 3] = x; b[j & 3] = a[i & 3]; a[i & 3] = 0;
    int z = b[k & 3]; cq_theta(&z, th); b[k & 3] = z;
    int mx = cq_measure(x); return mx * 5 + cq_measure(b[j & 3]); }
""")
        sp = spec("same_rail", "int reload(const double*,int,double);int grid(const double*,int,double);"
                  "int const_slot(int,int);int lossy(int,double);int widened(int,double);int va(int,double,int,int);"
                  "int r_live(int,double,int);int fs3(int,double,unsigned,unsigned,unsigned);"
                  "int fs3b(int,double,unsigned,unsigned,unsigned)",
                  [("reload", ["const double*", "int", "double"]), ("grid", ["const double*", "int", "double"]),
                   ("const_slot", ["int", "int"]), ("lossy", ["int", "double"]), ("widened", ["int", "double"]),
                   ("va", ["int", "double", "int", "int"]), ("r_live", ["int", "double", "int"]),
                   ("fs3", ["int", "double", "unsigned", "unsigned", "unsigned"]),
                   ("fs3b", ["int", "double", "unsigned", "unsigned", "unsigned"])],
                  setup="static double coef[4] = {0.3, 1.1, 0.7, 2.0};")
        S = lambda c, *a: {"call": c, "args": list(a)}
        cases = [  # (sample, gates, classical reads)
            (S(0, "coef", i32(1), HALF), 1, 1),     # q[0] is q[n - 1]
            (S(0, "coef", i32(2), HALF), 2, 0),
            (S(1, "coef", i32(1), HALF), 1, 1),     # q[0][1] is q[rows - 1][1], after quantum branches
            (S(1, "coef", i32(2), HALF), 2, 0),
            (S(2, i32(1), i32(0)), 1, 0),           # a slot rail holding a constant is measured
            (S(3, i32(5), HALF), 2, 0),             # (signed char)x leaves x's high bits unmeasured
            (S(4, i32(5), HALF), 1, 1),             # (long)x is x
            (S(5, i32(5), HALF, i32(2), i32(3)), 1, 0),   # sum3's result: the variadic x
            # s is a carried rail's header phi, a rail in every trip, also at zero trips (CR rule 14; a0434bd35, owner
            # 2026-11-15 cq-amtcn): no longer t's re-read (cq-q5sl)
            (S(6, i32(5), HALF, i32(0)), 2, 0),
            (S(6, i32(5), HALF, i32(1)), 2, 0),
            (S(7, i32(5), HALF, i32(0), i32(1), i32(2)), 1, 1),   # b[j] is x: either order (mem-n3 s3/s3b)
            (S(8, i32(5), HALF, i32(0), i32(1), i32(2)), 1, 1),
            (S(7, i32(5), HALF, i32(0), i32(1), i32(1)), 2, 0),   # b[j] rotated: another rail
            (S(8, i32(5), HALF, i32(0), i32(1), i32(1)), 2, 0),
        ]
        for smp, gates, reads in cases:
            rr = oracle.run_sample(o1, sp, smp)
            self.assertEqual(rr.violations, [], smp)
            ev = oracle.trace_sample(o1, sp, smp)
            got = [e["kind"] for e in ev if e["ev"] == "site" and e["kind"] in ("measure", "read")]
            self.assertEqual((got.count("measure"), got.count("read")), (gates, reads), (smp, ev))
            self.assertEqual(len(rr.measured), gates, smp)


class CollapseMerges(unittest.TestCase):
    """Review y1ll-n1 of the rule 2 collapse (bead cq-y1ll): (1) a merge the circuit holds as a rail,
    decided by a classical condition, is never classical because the incoming the sample ran is a
    constant (trip 0 of a loop, 25); (2) a constrained-FP result depends on the rounding mode and flags
    (80); (3) a library call writing through a pointer writes what may be the fp state (100: the flags
    come back through fesetexceptflag; taint holds the fexcept_t object as saved fp state, so a plain
    load of it is classical)."""

    def test_merges_and_fenv(self):
        o1 = compile_c("collapse_merges", """
#include <fenv.h>
int loop_acc(int x0, double t, int n, int c) {
    int x = x0; cq_theta(&x, t); int acc = 0;
    for (int i = 0; i < n; i++) acc = acc * c + x;
    return cq_measure(acc); }
int sel_const(int x0, double t, int b) { int x = x0; cq_theta(&x, t); int m = b ? x + 1 : 0; return cq_measure(m); }
#pragma STDC FENV_ACCESS ON
double qmode(double x0, double th, double k, double a, double b) {
    double x = x0; cq_theta(&x, th);
    fesetround(x > k ? FE_UPWARD : FE_DOWNWARD);
    double s = a + b;
    fesetround(FE_TONEAREST);
    return cq_measure(s); }
int saved_flags(double x0, double th, double c) {
    double x = x0; cq_theta(&x, th);
    double y = x / c;
    fexcept_t saved;
    fegetexceptflag(&saved, FE_INEXACT);
    double z = y * c;
    fesetexceptflag(&saved, FE_INEXACT);
    int m = (int)cq_measure(z);
    return m + cq_measure(fetestexcept(FE_ALL_EXCEPT)); }
#pragma STDC FENV_ACCESS OFF
int retry(int x0, double th, int k, int c, int m) {
    int x = x0; cq_theta(&x, th); int y;
recompute:
    if (x > k) { x -= k; goto recompute; }
    y = x * c;
    if (y > m) { x = x >> 1; goto recompute; }
    return cq_measure(y); }
""")
        sp = spec("collapse_merges", "int loop_acc(int,double,int,int);int sel_const(int,double,int);"
                  "double qmode(double,double,double,double,double);int saved_flags(double,double,double);"
                  "int retry(int,double,int,int,int)",
                  [("loop_acc", ["int", "double", "int", "int"]), ("sel_const", ["int", "double", "int"]),
                   ("qmode", ["double", "double", "double", "double", "double"]),
                   ("saved_flags", ["double", "double", "double"]),
                   ("retry", ["int", "double", "int", "int", "int"])])
        S = lambda c, *a: {"call": c, "args": list(a)}
        cases = [  # (sample, gates)
            (S(0, i32(5), HALF, i32(0), i32(3)), 1),    # trip 0: acc = 0 still a rail
            (S(0, i32(5), HALF, i32(3), i32(3)), 1),
            (S(1, i32(5), HALF, i32(0)), 1),            # the constant arm of a classical choice
            (S(1, i32(5), HALF, i32(1)), 1),
            (S(2, f64(1.5), HALF, f64(1.0), f64(0.1), f64(0.2)), 1),   # classical operands, quantum mode
            (S(3, f64(1.5), HALF, f64(3.0)), 2),        # the flags y's division raised, through saved
        ]
        for smp, gates in cases:
            rr = oracle.run_sample(o1, sp, smp)
            self.assertEqual(rr.violations, [], smp)
            ev = oracle.trace_sample(o1, sp, smp)
            got = [e["kind"] for e in ev if e["ev"] == "site" and e["kind"] in ("measure", "read")]
            self.assertEqual((got.count("measure"), got.count("read")), (gates, 0), (smp, ev))
            self.assertEqual(len(rr.measured), gates, smp)
        # 54's header test region (x > k, then x * c > m) holds the shadows' calls: still one test, so
        # x0 = 0, 5 begin 0, 1 trips (as before the shadows)
        for x0, n in ((0, 0), (5, 1)):
            rr = oracle.run_sample(o1, sp, S(4, i32(x0), HALF, i32(3), i32(2), i32(9)))
            self.assertEqual([l["n"] for l in rr.outputs["loops"]], [n], x0)


class CollapseRepin(unittest.TestCase):
    """Bead cq-vo6v (CR rule 2 at CQ_spec 75588cd). (1) 94: the cell an atomic writes and the atomic's
    result are distinct values: measuring a later load of the cell leaves a cmpxchg's {loaded, equal}
    quantum; an atomicrmw's result is the old cell itself (a second measurement of it is a read).
    (2) 102: a signal handler that loads nothing and calls nothing writes a function of the signal
    number, so a cell it may write under a quantum branch depends on the branch condition only and
    collapses with its sources' measurement; a handler that loads keeps the cell opaque (measured)."""

    def counts(self, o1, sp, cases):
        for smp, want in cases:
            rr = oracle.run_sample(o1, sp, smp)
            self.assertEqual(rr.violations, [], smp)
            ev = oracle.trace_sample(o1, sp, smp)
            got = [e["kind"] for e in ev if e["ev"] == "site" and e["kind"] in ("measure", "read")]
            self.assertEqual((got.count("measure"), got.count("read")), want, (smp, ev))
            self.assertEqual(len(rr.measured), want[0], smp)

    def test_atomics(self):
        o1 = compile_c("collapse_atomics", """
int atom(int x0, double t, int c, int e) {
    int x = x0; cq_theta(&x, t); int cell = c;
    __atomic_store_n(&cell, x, __ATOMIC_SEQ_CST);
    int old = __atomic_fetch_add(&cell, c, __ATOMIC_SEQ_CST);
    int expected = e;
    int ok = __atomic_compare_exchange_n(&cell, &expected, old, 0, __ATOMIC_SEQ_CST, __ATOMIC_SEQ_CST);
    int now = __atomic_load_n(&cell, __ATOMIC_SEQ_CST);
    return cq_measure(now) + cq_measure(ok) + cq_measure(expected); }
int rmw_old(int x0, double t, int c) {
    int x = x0; cq_theta(&x, t); int cell = 0;
    __atomic_store_n(&cell, x, __ATOMIC_SEQ_CST);
    int old = __atomic_fetch_add(&cell, c, __ATOMIC_SEQ_CST);
    return cq_measure(x) + cq_measure(old); }
""")
        sp = spec("collapse_atomics", "int atom(int,double,int,int);int rmw_old(int,double,int);",
                  [("atom", ["int", "double", "int", "int"]), ("rmw_old", ["int", "double", "int"])])
        S = lambda c, *a: {"call": c, "args": list(a)}
        self.counts(o1, sp, [(S(0, i32(5), HALF, i32(3), i32(8)), (3, 0)),
                             (S(0, i32(5), HALF, i32(3), i32(1)), (3, 0)),
                             (S(1, i32(5), HALF, i32(3)), (1, 1))])

    def test_signal_handler(self):
        src = """
#include <signal.h>
static volatile sig_atomic_t hit;
static void h(int s) { hit = HANDLER; }
int handled(int x0, double t, int k) {
    int x = x0; cq_theta(&x, t); signal(SIGUSR1, h);
    if (x > k) raise(SIGUSR1);
    return cq_measure(x) + cq_measure(hit); }
"""
        S = lambda c, *a: {"call": c, "args": list(a)}
        for name, body, want in (("handler_args", "s", (1, 1)), ("handler_loads", "hit + s", (2, 0))):
            o1 = compile_c(name, src.replace("HANDLER", body))
            sp = spec(name, "int handled(int,double,int);", [("handled", ["int", "double", "int"])])
            self.counts(o1, sp, [(S(0, i32(5), HALF, i32(3)), want), (S(0, i32(1), HALF, i32(3)), want)])


class RunnerLeases(unittest.TestCase):
    """cq-5f7p: a runner another thread holds is never closed by the LRU eviction, so two evaluations
    in flight at once (threads of one process, MAX_RUNNERS small) never lose their runner directory
    (114 and 118 errored 'FileNotFoundError: .../cqo-run.*/samples' under load)."""

    SRC = "int f_q(int x0, double t) { int x = x0; cq_theta(&x, t); return x + %d; }\n"

    def setUp(self):
        oracle.close_runners()
        self.max = oracle.MAX_RUNNERS
        oracle.MAX_RUNNERS = 1   # every lease of a second executable evicts the first, if idle

    def tearDown(self):
        oracle.MAX_RUNNERS = self.max
        oracle.close_runners()

    def prog(self, n: int):
        name = f"lease{n}"
        o1 = compile_c(name, self.SRC % n)
        sp = spec(name, "int f_q(int,double)", [("f_q", ["int", "double"])])
        samples = [{"call": 0, "args": [i32(v), HALF]} for v in range(20)]
        exe = oracle.executable(o1, sp, oracle._pointer_samples(sp, samples))
        return exe, sp, samples, oracle.isolated(oracle.program(o1)[0])

    def batch(self, exe, sp, samples, iso):
        return [next(e["v"] for e in r.events if e["ev"] == "ret")
                for r in oracle._run_batch(exe, sp, samples, oracle.DEFAULT_TIMEOUT_MS, oracle.DEFAULT_TRIPCAP, iso)]

    def test_eviction_spares_a_leased_runner(self):
        (e1, s1, x1, i1), (e2, s2, x2, i2) = self.prog(1), self.prog(2)
        with oracle._lease(e1, 0) as r1:
            with oracle._lease(e2, 0) as r2:   # before cq-5f7p this closed r1 and removed its directory
                self.assertTrue(r1.dir.is_dir())
                r2.run(s2, x2, oracle.DEFAULT_TIMEOUT_MS, oracle.DEFAULT_TRIPCAP, i2)
            runs = r1.run(s1, x1, oracle.DEFAULT_TIMEOUT_MS, oracle.DEFAULT_TRIPCAP, i1)
            self.assertEqual(len(runs), len(x1))
        with oracle._lease(e2, 0):             # now r1 is idle: it is evicted and closed
            pass
        self.assertFalse(r1.dir.exists())

    def test_two_evaluations_concurrently(self):
        import threading
        progs = [self.prog(3), self.prog(4)]
        want = [[i32(v + 3) for v in range(20)], [i32(v + 4) for v in range(20)]]
        start = threading.Barrier(2)
        errors, got = [], [[], []]

        def one(j):
            try:
                start.wait()
                for _ in range(40):
                    got[j].append(self.batch(*progs[j]))
            except Exception as e:  # noqa: BLE001  (reported below, with its thread)
                errors.append(f"{j}: {type(e).__name__}: {e}")

        ts = [threading.Thread(target=one, args=(j,)) for j in (0, 1)]
        for t in ts:
            t.start()
        for t in ts:
            t.join()
        self.assertEqual(errors, [])
        for j in (0, 1):
            self.assertEqual(len(got[j]), 40)
            for g in got[j]:
                self.assertEqual([int(v, 16) for v in g], [int(v, 16) for v in want[j]])


class FlatMemory(unittest.TestCase):
    """CR §6, rulings Q8, Q16: named outputs, lifetime markers, direct host calls."""

    def test_named_output_in_memory(self):
        o1 = compile_c("gout", """
int dst = 7;
const int tab[2] = {1, 2};
int set_it(int x) { dst = x + tab[1]; return x; }
""")
        sp = spec("gout", "int set_it(int)", [("set_it", ["int"])])
        rr = oracle.run_sample(o1, sp, {"call": 0, "args": [i32(9)]})
        self.assertEqual([(m["name"], m["w"], int(m["v"], 16)) for m in rr.outputs["mem"]], [("dst", "i32", 11)])
        self.assertTrue(any(o["name"] == "tab" and o["size"] == 8 for o in rr.outputs["objects"]), rr.outputs["objects"])
        self.assertTrue(any(o["name"] == "set_it" for o in rr.outputs["objects"]))

    def test_lifetime_start_keeps_the_trip_before(self):
        # rule 20's one block: a block-scoped object re-entered by a loop holds what the trip before left
        o1 = compile_c("lifetime", """
__attribute__((noinline)) void touch(int *p) { *p = *p + 1; }
int reenter(int n) {
    int r = 0;
    for (int i = 0; i < n; i++) { int a; touch(&a); r = a; }
    return r;
}
""")
        sp = spec("lifetime", "int reenter(int)", [("reenter", ["int"])])
        rr = oracle.run_sample(o1, sp, {"call": 0, "args": [i32(2)]})
        self.assertEqual(rr.violations, [])
        self.assertEqual(rr.outputs["ret"][0]["v"], {"w": "i32", "v": "0x2"})

    def test_stand_ins_not_real_calls(self):
        # rulings Q8: nothing is printed, the result is fx_standin.h's, and an unknown callee logs too
        o1 = compile_c("stand", """
#include <stdio.h>
int ext_unknown(int);
int go(int x) { putchar(x); int r = ext_unknown(x); char b[8] = {0}; fgets(b, 8, stdin); return b[0] != 0 ? r : -1; }
""")
        sp = spec("stand", "int go(int)", [("go", ["int"])])
        rr = oracle.run_sample(o1, sp, {"call": 0, "args": [i32(65)]})
        self.assertEqual(rr.violations, [])
        self.assertEqual(rr.outputs["stdout"], "")
        self.assertEqual([e["name"] for e in rr.outputs["effects"]], ["putchar", "ext_unknown", "fgets"])
        self.assertEqual(rr.outputs["effects"][0]["args"], [{"w": "i32", "v": "0x41"}])
        self.assertEqual(rr.outputs["effects"][2]["args"][0]["p"], 1)
        ret = rr.outputs["ret"][0]["v"]
        self.assertNotEqual(ret["v"], "0xffffffff")   # fgets stored the input stream's first line (ruling Q5)

class Horizon(unittest.TestCase):
    """cq-jumn (CR 1351-1352, rulings Q3 part 1): a C program that would end early (exit) on a trip beyond K is stopped at the
    cutoff first: the sample is capped after K trips and never reaches the exit, so nothing after the horizon is compared
    (tests/loops-cutoff/probes/noexit.c na_exit's sample x = 0x806c50ff exits in trip 5)."""

    def test_exit_beyond_k(self):
        o1 = compile_c("horizon", """
#include <stdlib.h>
int na_exit(int x0, double th) {
  int x = x0; cq_theta(&x, th);
  int i = 0, acc = 0;
  while ((x >> i) & 1) {
    if (((x >> (i + 8)) & 1) != 0) { cq_phi(0.25); exit(3); }
    acc += i + 2;
    i++;
  }
  return cq_measure(acc);
}
""")
        sp = spec("horizon", "int na_exit(int,double)", [("na_exit", ["int", "double"])])
        r = oracle.run_samples(o1, sp, [{"call": 0, "args": [i32(0), HALF], "subst": {"na_exit:0": i32(0x806c50ff)}},
                                        {"call": 0, "args": [i32(0), HALF], "subst": {"na_exit:0": i32(0x0103)}}])
        self.assertTrue(r[0].outcome.startswith("cap:"), (r[0].outcome, r[0].loops))
        self.assertTrue(any(l["capped"] and l["n"] == 4 for l in r[0].loops), r[0].loops)
        self.assertFalse(r[1].outcome.startswith("cap:"), r[1].outcome)  # exit(3) in trip 1: within K, ends early


class InvertRegisters(unittest.TestCase):
    """CR rule 17 registers (owner 2026-11-26): a cq_invert region reverses the in-place updates of the registers live at its
    begin. The reference of §6: the registers after the end hold F⁻¹(s), the region's rotation list is that of the C region
    run from F⁻¹(s) (cqo_rt.c "cq_invert regions", OracleInstr.cpp classifyRegions)."""

    SRC = """
typedef unsigned char u8;
unsigned g_count;
void bump(void) { g_count++; }
/* cq-nw4yh: a bus cell's classical in-place update inside a region, inline and in a callee */
unsigned cell_inline(unsigned x0, double th) {
    unsigned x = x0; cq_theta(&x, th);
    cq_invert_begin(); g_count++; cq_invert_end();
    return g_count + 0 * cq_measure(x);
}
unsigned cell_call(unsigned x0, double th) {
    unsigned x = x0; cq_theta(&x, th);
    cq_invert_begin(); bump(); cq_invert_end();
    return g_count + 0 * cq_measure(x);
}
/* a register's +=, ^= and -= o: undone last first */
unsigned ops(unsigned a0, double ta, unsigned w, unsigned o) {
    unsigned a = a0; cq_theta(&a, ta);
    cq_invert_begin(); a += w; a ^= 5; a -= o; cq_invert_end();
    return cq_measure(a);
}
/* 214's invert_old_value: the old value read after its update in the region, and after the end */
unsigned old_value(unsigned a0, double ta, unsigned w, unsigned k, double p, double q) {
    unsigned a = a0; cq_theta(&a, ta);
    unsigned t = a;
    cq_invert_begin(); a += w; if (a * t == k) cq_phi(p); cq_invert_end();
    if (t == k) cq_phi(q);
    return cq_measure(a);
}
/* a value made in the region from the register and read after the end: recomputed from the register */
unsigned made(unsigned a0, double ta, unsigned w) {
    unsigned a = a0; cq_theta(&a, ta);
    cq_invert_begin(); a += w; unsigned z = a * 3; cq_invert_end();
    return cq_measure(z) + (cq_measure(a) << 16);
}
/* nested regions: the inner one reverses a -= w, the outer one the whole: F(a) = (a ^ 6) + w */
unsigned nested(unsigned a0, double ta, unsigned w) {
    unsigned a = a0; cq_theta(&a, ta);
    cq_invert_begin(); a ^= 6; cq_invert_begin(); a -= w; cq_invert_end(); cq_invert_end();
    return cq_measure(a);
}
/* a measurement (a flush point) before the update: forward, the update after it reversed */
unsigned flushed(unsigned a0, double ta, unsigned y0, double ty, unsigned w) {
    unsigned a = a0, y = y0; cq_theta(&a, ta); cq_theta(&y, ty);
    cq_invert_begin(); unsigned m = cq_measure(y); a += w; cq_invert_end();
    return cq_measure(a) + (m << 16);
}
/* classical code in the region (a host-resident object, rule 20) runs forward, once, however often the oracle runs it */
unsigned classical(unsigned a0, double ta, unsigned w) {
    unsigned a = a0; cq_theta(&a, ta);
    volatile unsigned counter = 0;
    cq_invert_begin(); a += w; counter = counter + 1; cq_invert_end();
    return cq_measure(a) + (counter << 24);
}
/* a substituted rotation of the register inside the region: F is no bijection, no F^-1(s) */
unsigned broken(unsigned a0, double ta, unsigned w, double t2) {
    unsigned a = a0; cq_theta(&a, ta);
    cq_invert_begin(); a += w; cq_theta(&a, t2); cq_invert_end();
    return cq_measure(a);
}
/* a sum the region only compares */
unsigned temp_sum(unsigned x0, double tx, unsigned z0, double tz, double p) {
    unsigned x = x0, z = z0; cq_theta(&x, tx); cq_theta(&z, tz);
    cq_invert_begin(); if (x + z > 3) cq_phi(p); cq_invert_end();
    return cq_measure(x) + cq_measure(z);
}
/* the knapsack items of 214: the region is PREP's adjoint */
#define PREP if (rem >= 5) cq_theta(&x0, t); rem -= x0 ? 5 : 0; profit += x0 ? 18 : 0; \\
             if (rem >= 9) cq_theta(&x1, t); rem -= x1 ? 9 : 0; profit += x1 ? 27 : 0;
int prepare(u8 r0, double tr, u8 p0, double tp, double t, double p) {
    bool x0 = 0, x1 = 0;
    u8 rem = r0, profit = p0;
    cq_theta(&rem, tr); cq_theta(&profit, tp);
    PREP
    if (profit > 40) cq_phi(p);
    cq_invert_begin(); PREP cq_invert_end();
    return cq_measure(rem) | cq_measure(profit) << 8 | cq_measure(x0) << 16 | cq_measure(x1) << 17;
}
"""
    PROTOS = ("unsigned cell_inline(unsigned,double);unsigned cell_call(unsigned,double);"
              "unsigned ops(unsigned,double,unsigned,unsigned);"
              "unsigned old_value(unsigned,double,unsigned,unsigned,double,double);unsigned made(unsigned,double,unsigned);"
              "unsigned nested(unsigned,double,unsigned);unsigned flushed(unsigned,double,unsigned,double,unsigned);"
              "unsigned classical(unsigned,double,unsigned);unsigned broken(unsigned,double,unsigned,double);"
              "int prepare(unsigned char,double,unsigned char,double,double,double);"
              "unsigned temp_sum(unsigned,double,unsigned,double,double)")
    CALLS = [("cell_inline", ["unsigned", "double"]), ("cell_call", ["unsigned", "double"]),
             ("ops", ["unsigned", "double", "unsigned", "unsigned"]),
             ("old_value", ["unsigned", "double", "unsigned", "unsigned", "double", "double"]),
             ("made", ["unsigned", "double", "unsigned"]), ("nested", ["unsigned", "double", "unsigned"]),
             ("flushed", ["unsigned", "double", "unsigned", "double", "unsigned"]),
             ("classical", ["unsigned", "double", "unsigned"]), ("broken", ["unsigned", "double", "unsigned", "double"]),
             ("prepare", ["unsigned char", "double", "unsigned char", "double", "double", "double"]),
             ("temp_sum", ["unsigned", "double", "unsigned", "double", "double"])]

    @classmethod
    def setUpClass(cls):
        cls.o1 = compile_c("invreg", cls.SRC)
        cls.sp = spec("invreg", cls.PROTOS, cls.CALLS)

    def ret(self, call, args, **kw):
        return int(rets(self.o1, self.sp, [dict({"call": call, "args": args}, **kw)])[0], 16)

    def sites(self, call, args, **kw):
        ev = oracle.trace_sample(self.o1, self.sp, dict({"call": call, "args": args}, **kw))
        return [(e["fn"], e["site"], e["kind"]) for e in ev if e["ev"] == "site" and e["kind"] != "measure"]

    def test_cell(self):
        # cq-nw4yh: g_count++ in a region is g_count - 1 after it, inline or in a callee (rule 17 Memory)
        self.assertEqual(self.ret(0, [i32(3), HALF]), 0xFFFFFFFF)
        self.assertEqual(self.ret(1, [i32(3), HALF]), 0xFFFFFFFF)

    def test_temporary_sum(self):
        # x + z read only by a compare in the region is a value made in the region, no update of x (eff-invert p_two)
        self.assertEqual(self.ret(10, [i32(10), HALF, i32(3), HALF, f64(0.25)]), 13)

    def test_ops(self):
        for a, w, o in [(0, 1, 2), (100, 7, 3), (0xFFFFFFF0, 0x20, 0x11)]:
            self.assertEqual(self.ret(2, [i32(a), HALF, i32(w), i32(o)]), (((a + o) & 0xFFFFFFFF ^ 5) - w) & 0xFFFFFFFF,
                             (a, w, o))

    def test_old_value(self):
        # the image and t are the register after the end (a - w); the region's phase reads a * (a - w) == k: the run
        # from F⁻¹(s) (214); the phase after the end reads t = a - w
        a, w = 9, 4
        for k, inside, after in [(9 * 5, True, False), (5, False, True), (1, False, False)]:
            args = [i32(a), HALF, i32(w), i32(k), f64(0.3), f64(0.2)]
            self.assertEqual(self.ret(3, args), a - w)
            kinds = [s[2] for s in self.sites(3, args)]
            want = ["theta", "invert_begin"] + (["phi"] if inside else []) + ["invert_end"] + (["phi"] if after else [])
            self.assertEqual(kinds, want, k)

    def test_made_in_region(self):
        self.assertEqual(self.ret(4, [i32(10), HALF, i32(3)]), 21 | 7 << 16)   # z = 3 * (a - w), recomputed after the end

    def test_nested(self):
        self.assertEqual(self.ret(5, [i32(10), HALF, i32(3)]), (10 - 3) ^ 6)

    def test_flush_before_update(self):
        self.assertEqual(self.ret(6, [i32(10), HALF, i32(7), HALF, i32(3)]), 7 | 7 << 16)

    def test_classical_forward_once(self):
        # the region runs twice in the oracle (the second from F⁻¹(s)); the counter is put back between the runs
        self.assertEqual(self.ret(7, [i32(10), HALF, i32(3)]), 7 | 1 << 24)

    def test_no_inverse(self):
        # with the rotation inside substituted F is constant in a: no run from any start ends at s
        r = oracle.run_samples(self.o1, self.sp, [{"call": 8, "args": [i32(10), HALF, i32(3), HALF],
                                                    "subst": {"broken:2": i32(77)}}])[0]
        self.assertTrue(r.failed and r.reason.startswith("region-inverse"), (r.reason, r.notes))
        # without the substitution the rotation is the identity on basis states: a - w
        self.assertEqual(self.ret(8, [i32(10), HALF, i32(3), HALF]), 7)

    def test_prepare(self):
        # 214's invert_prepare with x0 = x1 = 1 (substituted): rem and profit back to r0, p0; the region's Ry's are PREP's,
        # with PREP's predicates (rem >= 5 on r0, rem >= 9 on r0 - 5): reached in the run from F⁻¹(s)
        one = "0x1"
        for r0, ry in [(20, ["prepare:2", "prepare:3"]), (12, ["prepare:2"]), (3, [])]:
            sub = {"prepare:2": one, "prepare:3": one, "prepare:6": one, "prepare:7": one}
            args = ["0x%x" % r0, HALF, "0x0", HALF, HALF, f64(0.25)]
            x0 = 1 if r0 >= 5 else 0
            x1 = 1 if r0 - 5 * x0 >= 9 else 0
            v = self.ret(9, args, subst=sub)
            self.assertEqual((v & 0xFF, v >> 8 & 0xFF, v >> 16 & 1, v >> 17 & 1), (r0, 0, x0, x1), r0)
            region = [f"{s[0]}:{s[1]}" for s in self.sites(9, args, subst=sub) if s[2] == "theta"][len(ry) + 2:]
            self.assertEqual(region, [s.replace(":2", ":6").replace(":3", ":7") for s in ry], r0)


class InvertRegisterLoops(unittest.TestCase):
    """CR rule 17 registers in a classically bounded loop inside a region (M2a, 2026-11-27): each executed trip's in-place
    update is the register's; the region leaves F⁻¹(s), its rotations are the run from F⁻¹(s)'s (cqo_rt.c, classifyRegions)."""

    SRC = """
typedef unsigned char u8;
const u8 W[4] = {5, 9, 3, 7};
/* Grover's knapsack item loop: the compare reads the register in the trip, before the trip's update */
int items(u8 r0, double tr, unsigned c0, double tc, int n, double p) {
    u8 rem = r0; unsigned c = c0;
    cq_theta(&rem, tr); cq_theta(&c, tc);
    cq_invert_begin();
    for (int i = 0; i < n; i++) { if (rem >= W[i]) cq_phi(p); rem -= (c >> i) & 1 ? W[i] : 0; }
    cq_invert_end();
    return cq_measure(rem);
}
/* a plain accumulator */
unsigned accum(unsigned a0, double ta, unsigned x0, double tx, int n) {
    unsigned a = a0, x = x0;
    cq_theta(&a, ta); cq_theta(&x, tx);
    cq_invert_begin();
    for (int i = 0; i < n; i++) a += x ^ i;
    cq_invert_end();
    return cq_measure(a);
}
/* eff-invert rl_cross: the trip's operand reads the register's value of the trip before (prev): computed from the
   register's chain, so no in-place form (CR rule 17): the loop runs forward */
unsigned char cross_op(unsigned char a0, double ta, unsigned char x0, double tx, int n) {
    unsigned char a = a0, x = x0, prev = 0;
    cq_theta(&a, ta); cq_theta(&x, tx);
    cq_invert_begin();
    for (int i = 0; i < n; ++i) { unsigned char o = (unsigned char)(prev * 3) ^ x; prev = a; a += o; }
    cq_invert_end();
    return cq_measure(a);
}
/* a value of the register carried to the next trip (the pass's option C leaves such a loop forward; the oracle reverses) */
unsigned cross(unsigned a0, double ta, int n, double p) {
    unsigned a = a0; cq_theta(&a, ta);
    cq_invert_begin();
    unsigned prev = 0;
    for (int i = 0; i < n; i++) { if (prev == a + 1) cq_phi(p); prev = a; a -= i ^ 1; }
    cq_invert_end();
    return cq_measure(a);
}
/* cq-ou1ff: the bare knapsack step; -O1 folds it into u = rem - W[i] (read by the sign test) and rem' = select c_i, u, rem */
int bare(u8 r0, double tr, unsigned c0, double tc, int n, double p) {
    u8 rem = r0; unsigned c = c0;
    cq_theta(&rem, tr); cq_theta(&c, tc);
    cq_invert_begin();
    for (int i = 0; i < n; i++) { rem -= W[i]; if ((signed char)rem >= 0) cq_phi(p); rem += (c >> i) & 1 ? 0 : W[i]; }
    cq_invert_end();
    return cq_measure(rem);
}
"""
    PROTOS = ("int items(unsigned char,double,unsigned,double,int,double);"
              "unsigned accum(unsigned,double,unsigned,double,int);unsigned cross(unsigned,double,int,double);"
              "unsigned char cross_op(unsigned char,double,unsigned char,double,int);"
              "int bare(unsigned char,double,unsigned,double,int,double)")
    CALLS = [("items", ["unsigned char", "double", "unsigned", "double", "int", "double"]),
             ("accum", ["unsigned", "double", "unsigned", "double", "int"]),
             ("cross", ["unsigned", "double", "int", "double"]),
             ("cross_op", ["unsigned char", "double", "unsigned char", "double", "int"]),
             ("bare", ["unsigned char", "double", "unsigned", "double", "int", "double"])]

    @classmethod
    def setUpClass(cls):
        cls.o1 = compile_c("invloop", cls.SRC)
        cls.sp = spec("invloop", cls.PROTOS, cls.CALLS)

    def run1(self, call, args):
        ev = oracle.trace_sample(self.o1, self.sp, {"call": call, "args": args})
        ret = next(e for e in ev if e["ev"] == "ret")
        return int(ret["v"], 16), sum(1 for e in ev if e["ev"] == "site" and e["kind"] == "phi")

    def test_items(self):
        W = [5, 9, 3, 7]
        for r0, c, n in [(20, 0b1011, 4), (8, 0b0110, 3), (0, 0b1111, 4), (30, 0, 2)]:
            start = (r0 + sum(W[i] for i in range(n) if c >> i & 1)) & 0xFF   # F⁻¹(s)
            rem, phis = start, 0
            for i in range(n):   # the run from F⁻¹(s): its compares
                phis += rem >= W[i]
                rem = (rem - (W[i] if c >> i & 1 else 0)) & 0xFF
            self.assertEqual(rem, r0)
            got = self.run1(0, ["0x%x" % r0, HALF, i32(c), HALF, i32(n), f64(0.25)])
            self.assertEqual(got, (start, phis), (r0, c, n))

    def test_accum(self):
        for a, x, n in [(100, 7, 3), (0, 0xFFFFFFFF, 4), (5, 1, 0)]:
            want = (a - sum(x ^ i for i in range(n))) & 0xFFFFFFFF
            self.assertEqual(self.run1(1, [i32(a), HALF, i32(x), HALF, i32(n)])[0], want, (a, x, n))

    def test_operand_from_an_earlier_trip(self):
        for a0, x, n in [(10, 5, 3), (200, 0x81, 4)]:
            a, prev = a0, 0
            for _ in range(n):   # forward: the update is a value made in the region
                o = (prev * 3 & 0xFF) ^ x
                prev, a = a, (a + o) & 0xFF
            self.assertEqual(self.run1(3, ["0x%x" % a0, HALF, "0x%x" % x, HALF, i32(n)])[0], a, (a0, x, n))

    def test_select_of_an_update_read_before(self):
        W = [5, 9, 3, 7]
        for r0, c, n in [(20, 0b1011, 4), (8, 0b0110, 3), (0x90, 0b1111, 4), (30, 0, 2)]:
            start = (r0 + sum(W[i] for i in range(n) if c >> i & 1)) & 0xFF   # F⁻¹(s)
            rem, phis = start, 0
            for i in range(n):   # the run from F⁻¹(s): its sign tests
                u = (rem - W[i]) & 0xFF
                phis += u < 0x80
                rem = u if c >> i & 1 else rem
            self.assertEqual(rem, r0)
            got = self.run1(4, ["0x%x" % r0, HALF, i32(c), HALF, i32(n), f64(0.25)])
            self.assertEqual(got, (start, phis), (r0, c, n))

    def test_cross_trip_reader(self):
        a, n = 50, 4
        start = (a + sum(i ^ 1 for i in range(n))) & 0xFFFFFFFF
        v, phis, prev = start, 0, 0
        for i in range(n):
            phis += prev == (v + 1) & 0xFFFFFFFF
            prev, v = v, (v - (i ^ 1)) & 0xFFFFFFFF
        self.assertEqual(self.run1(2, [i32(a), HALF, i32(n), f64(0.25)]), (start, phis))


class InvertRegisterKLoops(unittest.TestCase):
    """CR rule 17 registers in a K-loop inside a region (M2b, 2026-11-27): every executed trip's update is reversed; the K
    cut ends a run of the region from a guess and keeps its meaning (the sample ends there) for the run from F⁻¹(s)."""

    SRC = """
unsigned kloop(unsigned a0, double ta, unsigned x0, double tx) {
    unsigned a = a0, x = x0;
    cq_theta(&a, ta); cq_theta(&x, tx);
    cq_invert_begin();
    while (x > 0) { a += x; x >>= 1; }
    cq_invert_end();
    return cq_measure(a);
}
/* the trip count follows b, which the region updates before the loop: the run from s takes 8 trips (cut at K = 4),
   the run from F⁻¹(s) 2 */
unsigned kguess(unsigned a0, double ta, unsigned b0, double tb, unsigned m) {
    unsigned a = a0, b = b0;
    cq_theta(&a, ta); cq_theta(&b, tb);
    cq_invert_begin();
    b ^= m;
    unsigned t = b;
    while (t > 0) { a += t; t >>= 1; }
    cq_invert_end();
    return (cq_measure(a) & 0xFFFF) + (cq_measure(b) << 16);
}
"""

    @classmethod
    def setUpClass(cls):
        cls.o1 = compile_c("invkloop", cls.SRC)
        cls.sp = spec("invkloop", "unsigned kloop(unsigned,double,unsigned,double);"
                                  "unsigned kguess(unsigned,double,unsigned,double,unsigned)",
                      [("kloop", ["unsigned", "double", "unsigned", "double"]),
                       ("kguess", ["unsigned", "double", "unsigned", "double", "unsigned"])])

    def test_trip_counts(self):
        # K = 4: 0, K - 1, K trips reverse a's updates; K + 1 trips: the run from F⁻¹(s) is cut, the sample ends there
        for x, trips in [(0, 0), (0b111, 3), (0b1111, 4)]:
            want = (1000 - sum(x >> j for j in range(trips))) & 0xFFFFFFFF
            self.assertEqual(rets(self.o1, self.sp, [{"call": 0, "args": [i32(1000), HALF, i32(x), HALF]}]),
                             [hex(want)], x)
        r = oracle.run_samples(self.o1, self.sp, [{"call": 0, "args": [i32(1000), HALF, i32(0b11111), HALF]}])[0]
        self.assertTrue(r.outcome.startswith("cap:"), (r.outcome, r.reason, r.notes))
        self.assertEqual([(l["n"], l["capped"]) for l in r.loops], [(4, True)], r.loops)

    def test_guess_run_cut(self):
        r = oracle.run_samples(self.o1, self.sp, [{"call": 1, "args": [i32(1000), HALF, i32(3), HALF, i32(0xF0)]}])[0]
        self.assertFalse(r.failed, (r.reason, r.notes))
        self.assertEqual(r.outcome, "ret", r.notes)
        self.assertEqual(next(e["v"] for e in r.events if e["ev"] == "ret"), hex(996 + (0xF3 << 16)))
        # only the run from F⁻¹(s) is recorded: 2 trips, not cut
        self.assertEqual([(l["n"], l["capped"]) for l in r.loops], [(2, False)], r.loops)


class InvertOrbit(unittest.TestCase):
    """cq-stohd (CR rule 17, The reference of §6): F⁻¹(s) where an update's operand or a branch reads a value the region
    updated before it. The guess rounds can cycle there; the oracle then walks the orbit of s (cqo_rt.c "cq_invert
    regions"). Each entry returns the cells or registers right after the end: F⁻¹(s), checked against a brute-force
    inverse of the C region."""

    SRC = """
typedef struct { unsigned char m; bool left, pick; } node;
const unsigned char W[3] = {5, 9, 12};
/* bus cells: the operand of left's update reads the m the region made */
__attribute__((noinline)) static void add_then_test(node *x) {
    x->m += 3 * x->left;
    x->left ^= (x->m == 7);
}
int earlier(int m, int l, double t) {
    node x = {(unsigned char)m, (bool)l, 0};
    cq_theta(&x.m, t); cq_theta(&x.left, t);
    cq_invert_begin(); add_then_test(&x); cq_invert_end();
    return cq_measure(x.m) | cq_measure(x.left) << 8;
}
/* eff-invert ikc_load's region on bus cells: the branch reads pick, which the region updates; pick's operand reads m */
__attribute__((noinline)) static void step(node *x) {
    if (x->pick) x->m ^= 5;
    x->left ^= x->pick;
    x->pick ^= (x->m == 5);
}
int branch(int m, int l, int p, double t) {
    node x = {(unsigned char)m, (bool)l, (bool)p};
    cq_theta(&x.m, t); cq_theta(&x.left, t); cq_theta(&x.pick, t);
    cq_invert_begin(); step(&x); cq_invert_end();
    return cq_measure(x.m) | cq_measure(x.left) << 8 | cq_measure(x.pick) << 9;
}
/* the same in a classically bounded loop (a call per trip: -O1 would keep the cells in registers across the trips,
   their stores then kept stores, flush points) */
__attribute__((noinline)) static void stepw(node *x, unsigned char w) {
    if (x->pick) x->m ^= w;
    x->pick ^= (x->m == w);
}
__attribute__((noinline)) static void steps(node *x, int n) {
    for (int i = 0; i < n; i++) stepw(x, W[i]);
}
int loop(int m, int p, int n, double t) {
    node x = {(unsigned char)m, 0, (bool)p};
    cq_theta(&x.m, t); cq_theta(&x.pick, t);
    cq_invert_begin(); steps(&x, n); cq_invert_end();
    return cq_measure(x.m) | cq_measure(x.pick) << 9;
}
"""

    @classmethod
    def setUpClass(cls):
        cls.o1 = compile_c("invorbit", "#include <stdbool.h>\n" + cls.SRC)
        cls.sp = spec("invorbit", "int earlier(int,int,double);int branch(int,int,int,double);"
                                  "int loop(int,int,int,double)",
                      [("earlier", ["int", "int", "double"]), ("branch", ["int", "int", "int", "double"]),
                       ("loop", ["int", "int", "int", "double"])])

    def ret(self, call, args):
        r = oracle.run_samples(self.o1, self.sp, [{"call": call, "args": args}])[0]
        self.assertFalse(r.failed, (r.reason, r.notes))
        return int(next(e["v"] for e in r.events if e["ev"] == "ret"), 16)

    @staticmethod
    def inverse(f, s, domain):
        pre = [x for x in domain if f(x) == s]
        assert len(pre) == 1, (s, pre)
        return pre[0]

    def test_operand_reads_an_earlier_update(self):
        def f(x):
            m, l = x
            m = (m + 3 * l) & 0xFF
            return m, l ^ (m == 7)
        dom = [(m, l) for m in range(256) for l in (0, 1)]
        for s in [(7, 0), (7, 1), (10, 1), (4, 0), (0, 1)]:
            m, l = self.inverse(f, s, dom)
            self.assertEqual(self.ret(0, [i32(s[0]), i32(s[1]), HALF]), m | l << 8, s)

    def test_branch_the_region_changes(self):
        def step(x):
            m, l, p = x
            if p:
                m ^= 5
            l ^= p
            return m, l, p ^ (m == 5)
        dom = [(m, l, p) for m in range(256) for l in (0, 1) for p in (0, 1)]
        for s in [(0, 0, 1), (5, 1, 0), (0, 1, 1), (5, 0, 1), (7, 1, 1)]:
            m, l, p = self.inverse(step, s, dom)
            self.assertEqual(self.ret(1, [i32(s[0]), i32(s[1]), i32(s[2]), HALF]), m | l << 8 | p << 9, s)

    def test_loop_of_updates(self):
        W = [5, 9, 12]
        def steps(x, n):
            m, p = x
            for i in range(n):
                if p:
                    m ^= W[i]
                p ^= m == W[i]
            return m, p
        dom = [(m, p) for m in range(256) for p in (0, 1)]
        for s, n in [((0, 1), 3), ((12, 0), 3), ((9, 1), 2), ((5, 0), 1), ((4, 1), 3)]:
            m, p = self.inverse(lambda x: steps(x, n), s, dom)
            self.assertEqual(self.ret(2, [i32(s[0]), i32(s[1]), i32(n), HALF]), m | p << 9, (s, n))


class TapeRegions(unittest.TestCase):
    """cq-4xyix (CR rule 5 Tape region, rule 17 Memory): inside cq_tape_begin(id)/cq_tape_end() a store is the gate
    `slot <-> cells; cells ^= v` on tape id's slot, forward too, and inside a cq_invert region no flush point but an update
    the region reverses (cqo_rt.c "tape regions", OracleInstr.cpp flushSites)."""

    SRC = """
unsigned char cell, two[2];
/* R then cq_invert(R) on one tape: the cell is back at init */
unsigned undo(unsigned char init, unsigned char v0, double t) {
    unsigned char v = v0; cq_theta(&v, t);
    cell = init;
    cq_tape_begin(1); cell = v; cq_tape_end();
    cq_invert_begin(); cq_tape_begin(1); cell = v; cq_tape_end(); cq_invert_end();
    return cell;
}
/* R twice forward on one tape: the second run meets the slot the first left (init), cell = init ^ v */
unsigned twice(unsigned char init, unsigned char v0, double t) {
    unsigned char v = v0; cq_theta(&v, t);
    cell = init;
    cq_tape_begin(1); cell = v; cq_tape_end();
    cq_tape_begin(1); cell = v; cq_tape_end();
    return cell;
}
/* a memset's byte stores on the tape, then its undo */
unsigned mem(unsigned char init, unsigned char v0, double t) {
    unsigned char v = v0; cq_theta(&v, t);
    two[0] = init; two[1] = init + 1;
    cq_tape_begin(2); __builtin_memset(two, v, 2); cq_tape_end();
    cq_invert_begin(); cq_tape_begin(2); __builtin_memset(two, v, 2); cq_tape_end(); cq_invert_end();
    return two[0] | two[1] << 8;
}
"""

    @classmethod
    def setUpClass(cls):
        cls.o1 = compile_c("tape", cls.SRC)
        cls.sp = spec("tape", "unsigned undo(unsigned char,unsigned char,double);"
                              "unsigned twice(unsigned char,unsigned char,double);"
                              "unsigned mem(unsigned char,unsigned char,double)",
                      [(f, ["unsigned char", "unsigned char", "double"]) for f in ("undo", "twice", "mem")])

    def run1(self, call, init, v):
        r = oracle.run_samples(self.o1, self.sp, [{"call": call, "args": ["0x%02x" % init, "0x%02x" % v, HALF]}])[0]
        self.assertFalse(r.failed, (r.reason, r.notes))
        return int(next(e["v"] for e in r.events if e["ev"] == "ret"), 16), r

    def test_undo(self):
        for init, v in [(0, 5), (0x3C, 0xA1), (7, 7)]:
            got, r = self.run1(0, init, v)
            self.assertEqual(got, init, (init, v))
            # the store in the inverted tape region is no flush point
            self.assertFalse(any(e["ev"] == "flush" for e in r.events), r.events)

    def test_second_forward_run(self):
        for init, v in [(0, 5), (0x3C, 0xA1)]:
            self.assertEqual(self.run1(1, init, v)[0], init ^ v, (init, v))

    def test_memset_undo(self):
        self.assertEqual(self.run1(2, 0x10, 0x99)[0], 0x10 | 0x11 << 8)


class LoopRemeasure(unittest.TestCase):
    """cq-1zt6z (CR rule 2, "Collapse is static"): a cq_measure in a classically bounded loop of a value the loop's entry
    reaches unmeasured is a measurement in every trip (the pass measures a copy each trip), never a re-read of the earlier
    trip's outcome; one measured before the loop is a re-read in every trip. Inside a cq_invert region each is a flush
    point (rule 17), so the phases between them run forward."""

    def test_measure_each_trip(self):
        o1 = compile_c("lremeas", """
int lr_in(unsigned char b0, double tb, int n) {
    unsigned char b = b0; cq_theta(&b, tb);
    int s = 0;
    for (int i = 0; i < n; ++i) s += cq_measure(b);
    return s;
}
int lr_before(unsigned char b0, double tb, int n) {
    unsigned char b = b0; cq_theta(&b, tb);
    int s = cq_measure(b);
    for (int i = 0; i < n; ++i) s += cq_measure(b);
    return s;
}
""")
        sp = spec("lremeas", "int lr_in(unsigned char,double,int);int lr_before(unsigned char,double,int)",
                  [("lr_in", ["unsigned char", "double", "int"]), ("lr_before", ["unsigned char", "double", "int"])])
        kinds = lambda c: [e["kind"] for e in oracle.trace_sample(o1, sp, {"call": c, "args": ["0x5", HALF, i32(3)]})
                           if e["ev"] == "site" and e["kind"] in ("measure", "read")]
        self.assertEqual(kinds(0), ["measure"] * 3)
        self.assertEqual(kinds(1), ["measure"] + ["read"] * 3)


class TraceParse(unittest.TestCase):
    """cq-p9pty: the trace readers' fast path (json.loads's own scanner) gives json.loads's value, and raises or marks a
    bad line as json.loads did, on every kind of line (no build needed)."""
    LINES = ['{"ev":"x","a":[1,2.5,"\\u00e9",null,true]}', ' {"a":1} ', '{"a":1}x', '{"a":1', '1,2', '﻿{}',
             '', '1e400', '"s"', '{"a":"\x01"}', '[1,2]\n', '1\r', '{"a":1}{"b":2}']

    def _same(self, a, b):
        self.assertEqual(repr(a), repr(b))

    def test_oracle_trace_pairs(self):
        import json
        for e in self.LINES:
            line = f"3\t{e}"
            try:
                want = (3, json.loads(e))
            except json.JSONDecodeError as x:
                with self.assertRaises(json.JSONDecodeError) as cm:
                    list(oracle._trace_pairs(line))
                self.assertEqual(str(cm.exception), str(x), e)
                continue
            got = list(oracle._trace_pairs(line + "\n"))
            self.assertEqual(len(got), 1, e)
            self._same(got[0], want)

    def test_evaluator_line_event(self):
        import json
        from cqcheck import run
        for e in self.LINES:
            for line in (e, e + "\n"):
                try:
                    want = json.loads(line)
                except json.JSONDecodeError:
                    want = {"ev": run._BAD, "line": line.strip()}
                self._same(run._line_event(line), want)


if __name__ == "__main__":
    unittest.main(verbosity=2)
