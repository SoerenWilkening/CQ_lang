"""Checker input sampling (cq-w0-chk-drivers): DriverSpec to SampleSet.

Sample encoding (every consumer reads the bit pattern): `{"call": i, "args": [...]}`
where `i` indexes DriverSpec.calls and each argument is

  * a scalar: the hex bit pattern of the C value at its storage width, "0x..." (`_Bool` "0x0" or
    "0x1"; `long double` the 80-bit x87 pattern);
  * a pointer: the C expression of the drivers.txt call, never varied; for an argument with a fill
    (drivers.py "Driver objects", 60_qft's register array) followed by the elements' values,
    `<expr>@fill:<hex>,...`: each element is a quantum input of the edge, specials, exhaustive and
    random classes like a quantum scalar, written into the object before the call on every side.

Samples 0 .. len(calls)-1 are the drivers.txt calls themselves (the baseline), in order.

Classes (SampleSet.classes; every class is present, and a class with nothing in it says why):

  edge          per call: every quantum scalar input over 0, +-1, MIN, MAX (fp: 0, +-1, +-MAX,
                +-smallest normal), crossed when the product is small, one input at a time otherwise.
  specials      per call: every fp quantum input over +-0, +-Inf, NaN (quiet, negative with payload,
                signalling) and the smallest subnormal.
  exhaustive    per call: every input when the call's quantum scalar inputs total <= 8 bits (16 in
                the on-demand full mode, FULL_MODE_ENV).
  random_seed   {"seed", "quantum": per call, "classical": per call}: a seeded random set over the
                quantum inputs (N_RANDOM_QUANTUM per call; N_RANDOM_CLASSICAL classical) (classical arguments at their drivers.txt values) and a seeded set
                over the classical arguments.
  totalization  {"rows": [...]}: one entry per CR §2 row an instruction of the example can reach
                (site, row, the samples that hit it), or the reason it is empty.
  trips         {"K": 4, "loops": [...]}: per loop, a sample giving trip counts 0, K-1, K, K+1,
                or the reason the search found that count unreachable. A count is the C oracle's
                trip counter per activation (OracleInstr.cpp); trip 0 is an activation in which a
                guard branch skips the loop (-O1 rotates a for loop into a guarded do-while, so
                there trip 0 is the guard skipping it) or a header run leaves before a trip begins;
                each loop's "zero" says which (gaps.zero_meaning; owner ruling 2026-11-01). A count
                whose only reaching inputs run past the cost budget is {"empty", "uncovered":
                {"witness", "reach", "cost", "budget"}} (uncovered_targets, cq-g8md).

Per-call classes are `{"<call>": {"samples": [...]}}` or `{"<call>": {"empty": "<reason>"}}`.

cq_theta substitution (cq-arch Z4, cq-6m2; CR §6 item 1, "each cq_theta input replaced by a chosen
bit pattern"). A sample may also carry `"subst": {"<fn>:<site>": hex | [hex, ...]}`: the value each
reach of that cq_theta site takes (T1.1 site key; a list gives reach r its entry r mod len), on both
sides (oracle.py, run.py). A call's substituted sites are `drivers.substituted_sites`: those whose
register no varied scalar argument feeds (a register computed in the program, or read from a driver
object). For them the edge, specials, exhaustive and random classes hold, besides the argument
samples, samples at the drivers.txt arguments with substituted values: edge and specials one value per
site for every reach (crossed over the sites when the product is small, one site at a time otherwise);
exhaustive every value of every reach when the call's quantum argument bits plus its sites' bits,
each site counted once per reach of its drivers.txt run in the C oracle (at least once), total <= 8;
random a seeded list of per-reach values per site. Such a class entry names the sites in "subst_sites".
Every other class keeps samples without "subst" (the sites keep the program's own values there).

The totalization rows and the trip counts are found by searching with a probe build of the
example's .O1.ll (`ProbeBuild`): the module with `cq_theta_*`/`cq_measure_*` as the identity,
`cq_phi` as a no-op, a probe before (or after) every instruction a §2 row names that logs its
operand values, an object table over globals, allocas, heap blocks and driver objects that turns
an address into (offset, object size), and a counter on every loop header. The probe build only
finds candidate inputs; it decides nothing about correctness. The trip samples are confirmed by
the C oracle's trip counters (`confirm_trips`).

The probe build runs as one server process per example (cq-wx6s): every sample runs in-process from
the restored post-setup state (RUNTIME_C), not in a child forked per sample.

Every observation is a function of the input only (cq-ir5z; orchestrator decision under
determinism, owner may override). An access outside its object (a mem site, or a memory
intrinsic's destination range) is caught by its probe before it happens and ends the sample right
there as `oob`, with the loop-header count at that point: the store never lands, so nothing after it
depends on what memory lies past the object (without it 55 writes a[i] up its stack until an unmapped
page, and some stores overwrite the probe's own state). Nontermination is only the step budget: a
sample ends as `timeout` after hdr_cap() loop-header executions (the cost budget, cq-g8md). No
wall-clock limit decides a sample:
HANG_CPU_S of CPU time in one sample (a loop the budget does not count, inside an uninstrumented
library function) and HANG_WALL_S of wall time with no output from the server are hang guards that
raise ProbeError, an internal error of the checker, never a sample outcome. Beyond the mem sites
(cq-z8gj): a load or store at a constant offset from a global or a fixed-size alloca is
range-checked as well (it was assumed in bounds), and so are the ranges the C library's
memory and string functions access (memcpy, memmove, memset, memcmp, bcmp, bzero: their n bytes;
strlen, strcpy, stpcpy, strcat: a terminating NUL inside the object, and the copy's destination
range). Every sample starts on a fresh, zeroed sample stack, and a module that allocates or frees
heap memory runs every sample in a worker of its own forked from the post-setup state, whose batch
lines never touch the heap: an uninitialized read sees the same bytes in every sample. An address
under no known object (memory the C library hands out, a pointer forged from an integer) still
only makes the worker dirty: no object table bounds it.

Which candidates are kept: no sample of any class is one on which a memory access of the C program
reaches outside its object, faulting or not, unless the C oracle (cut at K) stops before that
access (cq-b19i): C leaves such an input undefined, so it is outside the program's domain
(cq-q9hd for classical addresses; cq-nqna, orchestrator decision, for quantum ones: a QROM, QRAM
or fat-pointer access past the C object). A memory site is any access at a variable offset, and
also one at a constant offset into an object whose size is fixed at run time (q[0] of a
zero-length VLA, cq-faa5; a[1] of a heap block of quantum size). The quantum classes (edge,
specials, exhaustive, random) are generated whole and then lose exactly their out-of-object
samples (`drop_out_of_domain`; the entry counts them in "out_of_domain"). A mem site's §2 rows
(index = n, index > n) are listed with that reason and never searched: an offset at or past its
object's end is such an access. A classical-set or search candidate is kept only when, beyond
that, its probe run returns and hits no LLVM-undefined §2 row (`ub_row`: division by zero,
INT_MIN / -1, a shift amount at or above W, an fptosi/fptoui of NaN, Inf or out of range; owner
ruling 2026-10-28, CLAUDE.md Domain, cq-f075): a candidate on which the C program does not
terminate, faults, or executes such an operation is outside the program's input domain. Every
class loses those samples as it loses out-of-object ones, and their totalization rows are listed
empty with that reason. Samples with cq_theta
substitutions are not probed (the probe build has no substitution).
"""
from __future__ import annotations

import bisect
import hashlib
from collections import Counter
import functools
import json
import math
import os
import random
import re
import shlex
import shutil
import select
import signal
import struct
import subprocess
import tempfile
import threading
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Set, Tuple

from cqcheck import drivers as D
from cqcheck.contracts import DriverSpec, SampleSet

K = 4
SEED = 20261027
LLVM_BIN = Path(os.environ.get("CQ_LLVM_BIN", "/usr/local/opt/llvm@19/bin"))
EXHAUSTIVE_BITS = 8            # owner decision cq-l1wi: exhaustive only up to 8 quantum bits
N_RANDOM_QUANTUM = 2048        # owner ruling cq-kjja: random quantum samples per call
N_RANDOM_CLASSICAL = 64        # owner ruling cq-kjja: random classical samples per call
# The on-demand full mode (owner ruling cq-kjja): exhaustive up to 16 quantum bits and 16384 random
# quantum samples per call. Only the owner turns it on, with FULL_MODE_ENV=1; no test, ctest entry,
# gate step or default path sets it, and CQ_FULL (the template tests' switch) does not enable it.
FULL_MODE_ENV = "CQ_SAMPLES_FULL_MODE"
FULL_EXHAUSTIVE_BITS = 16
FULL_N_RANDOM_QUANTUM = 16384


def full_mode() -> bool:
    """The on-demand full sampling mode: on only when $CQ_SAMPLES_FULL_MODE is exactly "1"."""
    return os.environ.get(FULL_MODE_ENV) == "1"


# The quick mode (owner, 2026-10-28: development runs must be fast; if too slow, fewer samples):
# $CQ_QUICK=1 (`cqcheck run` sets it unless --full). Every targeted class is generated as in the
# default mode; only the random sets and the search budget shrink. The gate runs the default mode.
QUICK_ENV = "CQ_QUICK"
QUICK_N_RANDOM_QUANTUM = 128
QUICK_N_RANDOM_CLASSICAL = 16
QUICK_SEARCH_BUDGET = 96


def quick_mode() -> bool:
    return os.environ.get(QUICK_ENV) == "1" and not full_mode()


def exhaustive_bits() -> int:
    return FULL_EXHAUSTIVE_BITS if full_mode() else EXHAUSTIVE_BITS


def n_random_quantum() -> int:
    if full_mode():
        return FULL_N_RANDOM_QUANTUM
    return QUICK_N_RANDOM_QUANTUM if quick_mode() else N_RANDOM_QUANTUM


def n_random_classical() -> int:
    return QUICK_N_RANDOM_CLASSICAL if quick_mode() else N_RANDOM_CLASSICAL


def search_budget() -> int:
    return QUICK_SEARCH_BUDGET if quick_mode() else SEARCH_BUDGET


CROSS_LIMIT = 1024
CROSS_Q = 8                  # quantum values per kept classical tuple (cq-qdpd)
SEARCH_BUDGET = 384          # probe runs per unmet target
SEARCH_BATCH = 48
# hang guards (cq-ir5z): internal errors, never a sample outcome
HANG_CPU_S = 20               # CPU seconds of one sample (ITIMER_PROF in the worker)
HANG_WALL_S = 120             # wall seconds with no byte from the probe server

# The cost budget (owner rulings 2026-11-01, cq-g8md; CR §6, coverage): a sample runs at most this many
# loop-header executions, counted on the C oracle (the probe counts the same headers, and stops a sample
# there as a timeout). Default 2^12 (owner 2026-11-01: the pre-cq-g8md limit). Nothing ever runs past
# it (owner override 2026-11-01: "this would take too much time"): a trip target no input reaches
# within it, while the budget stopped some constructed input, is reported as uncovered with the
# stopped inputs and their cost "> budget" (uncovered_targets); never compared, never counted green,
# never removed. `cqcheck run --cost-budget N` sets it; the budget is the checker's.
COST_BUDGET_ENV = "CQ_COST_BUDGET"
DEFAULT_COST_BUDGET = 1 << 12
NS_PER_HEADER_GUARD = 100     # hang guards of a run: 100 ns of CPU per header execution (at least 2 s)


def cost_budget() -> int:
    v = os.environ.get(COST_BUDGET_ENV)
    return int(v, 0) if v else DEFAULT_COST_BUDGET


def oracle_timeout_ms(cap: int) -> int:
    """The C oracle's per-sample CPU hang guard for a run of at most `cap` header executions."""
    from cqcheck import oracle
    return max(oracle.DEFAULT_TIMEOUT_MS, cap * NS_PER_HEADER_GUARD // 1_000_000)


class ProbeError(RuntimeError):
    """The probe server hung or died: an internal error of the checker, never a sample outcome."""


# ------------------------------------------------------------------------------------------------
# Value encoding
# ------------------------------------------------------------------------------------------------

def hexw(ct: D.CType, bits: int) -> str:
    w = ct.storage_bits
    bits &= (1 << w) - 1
    if ct.bits == 1:
        return "0x1" if bits & 1 else "0x0"
    return "0x" + format(bits, "0%dx" % ((w + 3) // 4))


def f64_bits(x: float) -> int:
    return struct.unpack("<Q", struct.pack("<d", x))[0]


def f32_bits(x: float) -> int:
    return struct.unpack("<I", struct.pack("<f", x))[0]


def f80_from_fraction(q: Fraction) -> int:
    """Round-to-nearest-even x87 extended encoding of a rational."""
    if q == 0:
        return 0
    sign = 1 if q < 0 else 0
    q = abs(q)
    e = q.numerator.bit_length() - q.denominator.bit_length()
    if Fraction(2) ** e > q:
        e -= 1
    while Fraction(2) ** (e + 1) <= q:
        e += 1
    # q in [2^e, 2^(e+1)); mantissa 64 bits with the explicit integer bit
    m = q / (Fraction(2) ** (e - 63))
    mi = m.numerator // m.denominator
    rem = m - mi
    if rem > Fraction(1, 2) or (rem == Fraction(1, 2) and mi & 1):
        mi += 1
    if mi >> 64:
        mi >>= 1
        e += 1
    be = e + 16383
    if be <= 0 or be >= 0x7fff:
        D.unimplemented(f"f80 literal out of the normal range: {q}")
    return (sign << 79) | (be << 64) | mi


def f80_from_float(x: float) -> int:
    if math.isnan(x):
        return (0x7fff << 64) | (0xC000000000000000)
    if math.isinf(x):
        return ((1 if x < 0 else 0) << 79) | (0x7fff << 64) | (1 << 63)
    if x == 0:
        return (1 << 79) if math.copysign(1, x) < 0 else 0
    return f80_from_fraction(Fraction(x))


def encode_c_literal(ct: D.CType, text: str) -> str:
    """A drivers.txt argument as a sample value."""
    if ct.kind == "p":
        return text.strip()
    t = text.strip()
    if ct.kind == "i":
        if not re.fullmatch(r"[-+0-9xXa-fA-FuUlL()\s]+", t):
            D.unimplemented(f"integer literal {text!r}")
        v = eval(re.sub(r"(?<=[0-9a-fA-F])[uUlL]+", "", t), {"__builtins__": {}})  # digits, signs only
        return hexw(ct, int(v))
    q = Fraction(t) if not re.search(r"[xX]", t) else Fraction(float.fromhex(t))
    if ct.bits == 32:
        return hexw(ct, f32_bits(float(q)))
    if ct.bits == 64:
        return hexw(ct, f64_bits(float(q)))
    return hexw(ct, f80_from_fraction(q) if q != 0 else 0)


@functools.lru_cache(maxsize=1 << 18)
def fp_class(bits: int, w: int) -> str:
    """fp_kind(bits, w)[0], without computing the value (the §2 rows' distances ask it per record)."""
    if w == 80:
        exp = (bits >> 64) & 0x7fff
        mant = bits & ((1 << 64) - 1)
        ib = mant >> 63
        if exp == 0x7fff:
            if not ib:
                return "noncanon"
            return "inf" if mant == 1 << 63 else "nan"
        if exp == 0:
            if mant == 0:
                return "zero"
            return "noncanon" if ib else "sub"
        return "norm" if ib else "noncanon"
    eb, mb = _FP_FIELDS[w]
    exp = (bits >> mb) & ((1 << eb) - 1)
    mant = bits & ((1 << mb) - 1)
    if exp == (1 << eb) - 1:
        return "inf" if mant == 0 else "nan"
    if exp == 0:
        return "zero" if mant == 0 else "sub"
    return "norm"


_FP_FIELDS = {16: (5, 10), 17: (8, 7), 32: (8, 23), 64: (11, 52)}


@functools.lru_cache(maxsize=1 << 16)
def fp_kind(bits: int, w: int) -> Tuple[str, Optional[Fraction]]:
    """('nan'|'inf'|'zero'|'sub'|'norm'|'noncanon', value) of an fp bit pattern of width w."""
    if w == 80:
        exp = (bits >> 64) & 0x7fff
        mant = bits & ((1 << 64) - 1)
        sign = -1 if bits >> 79 & 1 else 1
        ib = mant >> 63
        if exp == 0x7fff:
            if not ib:
                return "noncanon", None
            return ("inf", None) if mant == 1 << 63 else ("nan", None)
        if exp == 0:
            if mant == 0:
                return "zero", Fraction(0)
            return ("noncanon" if ib else "sub"), sign * Fraction(mant) * Fraction(2) ** (1 - 16383 - 63)
        if not ib:
            return "noncanon", None
        return "norm", sign * Fraction(mant) * Fraction(2) ** (exp - 16383 - 63)
    eb, mb = {16: (5, 10), 17: (8, 7), 32: (8, 23), 64: (11, 52)}[w]
    w = _fp_storage(w)
    exp = (bits >> mb) & ((1 << eb) - 1)
    mant = bits & ((1 << mb) - 1)
    sign = -1 if bits >> (w - 1) & 1 else 1
    bias = (1 << (eb - 1)) - 1
    if exp == (1 << eb) - 1:
        return ("inf", None) if mant == 0 else ("nan", None)
    if exp == 0:
        if mant == 0:
            return "zero", Fraction(0)
        return "sub", sign * Fraction(mant) * Fraction(2) ** (1 - bias - mb)
    return "norm", sign * Fraction((1 << mb) | mant) * Fraction(2) ** (exp - bias - mb)


def int_edges(ct: D.CType) -> List[int]:
    w = ct.bits
    if w == 1:
        return [0, 1]
    m = (1 << w) - 1
    if ct.signed:
        return [0, 1, m, 1 << (w - 1), (1 << (w - 1)) - 1]       # 0, 1, -1, MIN, MAX
    return [0, 1, m, 1 << (w - 1)]                                 # 0, 1, MAX (= -1), 2^(W-1)


def fp_edges(ct: D.CType) -> List[int]:
    if ct.bits == 32:
        vals = [0.0, 1.0, -1.0, 3.4028234663852886e38, -3.4028234663852886e38, 1.1754943508222875e-38,
                -1.1754943508222875e-38]
        return [f32_bits(v) for v in vals]
    if ct.bits == 64:
        vals = [0.0, 1.0, -1.0, 1.7976931348623157e308, -1.7976931348623157e308, 2.2250738585072014e-308,
                -2.2250738585072014e-308]
        return [f64_bits(v) for v in vals]
    mx = (0x7ffe << 64) | ((1 << 64) - 1)
    mn = (1 << 64) | (1 << 63)
    return [0, f80_from_float(1.0), f80_from_float(-1.0), mx, mx | (1 << 79), mn, mn | (1 << 79)]


def fp_specials(ct: D.CType) -> List[int]:
    if ct.bits == 32:
        return [0, 0x80000000, 0x7f800000, 0xff800000, 0x7fc00000, 0xffc12345, 0x7fa00000, 0x00000001]
    if ct.bits == 64:
        return [0, 1 << 63, 0x7ff0000000000000, 0xfff0000000000000, 0x7ff8000000000000,
                0xfff8000000012345, 0x7ff4000000000000, 1]
    inf = (0x7fff << 64) | (1 << 63)
    return [0, 1 << 79, inf, inf | (1 << 79), (0x7fff << 64) | 0xC000000000000000,
            (1 << 79) | (0x7fff << 64) | 0xC000000000012345, (0x7fff << 64) | 0xA000000000000000, 1]


def f80_noncanonical() -> List[int]:
    """Pseudo-NaN, pseudo-Inf, unnormal and pseudo-denormal x87 encodings (CR §2)."""
    return [(0x7fff << 64) | 0x4000000000000000, (0x7fff << 64), (0x3fff << 64) | 0x4000000000000000,
            (1 << 63) | 1]


# ------------------------------------------------------------------------------------------------
# Probe build
# ------------------------------------------------------------------------------------------------

RUNTIME_C = r"""
/* The probe runtime (cq-wx6s). One process per example serves every sample: the driver's setup runs
 * once, then the master reads batches from stdin ("B <n>" and n records `<call> <arg>...`) and runs
 * them in a worker it forks from the post-setup state. The worker runs the samples one after another
 * in-process: before each it restores the main image's writable data (the module's globals and the
 * driver objects), the runtime's per-sample state and the floating-point environment to their
 * post-setup values, which is the state a child forked per sample starts from. A sample that may
 * have left state behind that this does not restore (a signal other than SIGFPE, an access outside
 * its object or into no known object, a memory intrinsic past its object, a large heap) ends its
 * worker after its output is written, and the master forks the next worker for the following sample;
 * a sample that kills its worker (a stack overflow) reports nothing, as a forked child would not.
 * An access outside its object is stopped before it happens (__cqd_m, __cqd_mi): the sample ends as
 * "oob" and the access never lands (cq-ir5z). Each sample's output goes to stdout in one write, its
 * last line "E <how> <code> <header executions>"; "D" ends a batch. */
#define _DARWIN_C_SOURCE
#include <stdarg.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <signal.h>
#include <setjmp.h>
#include <unistd.h>
#include <fcntl.h>
#include <fenv.h>
#include <stdbool.h>
#include <sys/wait.h>
#include <sys/time.h>
#include <sys/mman.h>
#include <sys/resource.h>
#include <mach-o/getsect.h>
#include <mach-o/ldsyms.h>
#include <pthread.h>
#include <errno.h>
#define CAP 64
#define NSITE 65536
#define NOBJ 65536
#define NLOOP 4096
#define OUTCAP (1 << 22)
#define NPT 4096
#define GID0 0x40000000u
/* the example's counts, defined by its driver (the runtime object is the same for every example) */
extern const int cqd_nsites, cqd_nloops, cqd_isolate;
#define NS_USED ((size_t)(cqd_nsites < NSITE ? cqd_nsites : NSITE))
#define NL_USED ((size_t)(cqd_nloops < NLOOP ? cqd_nloops : NLOOP))
typedef struct {
    size_t len; int nob; int done; long long hdrs, calls;
    unsigned char pcount[NSITE], mcount[NSITE], ocount[NSITE];
    long long cnt[NLOOP]; unsigned char has[NLOOP], ctx[NLOOP], ent[NLOOP], tc[NLOOP];
    uintptr_t ob[NOBJ]; uint64_t os[NOBJ]; uint32_t oi[NOBJ], osite[NOBJ]; uint32_t serial;
    uintptr_t pta[NPT], ptv[NPT]; uint32_t pti[NPT]; int ptn;
    char buf[OUTCAP];
} cqd_state;
typedef struct {
    sigjmp_buf jb; volatile int in; volatile int dirty; long cur; int out_fd; fenv_t fenv0;
    char **tok; int ntok;
    char **lines; long nlines, cap;     /* the batch (kept here: __DATA is restored per sample) */
    char *arena[1024]; size_t arena_n[1024]; int narena; size_t used;   /* its text, off the heap */
    long long hdrcap; long hang_s;      /* the batch's step budget and hang guard (cq-g8md) */
} cqd_ctl;
static cqd_state *S, *B;     /* the sample's state, and its post-setup base */
static cqd_ctl *C;
static volatile long *P;     /* shared with the master: the sample in progress */
/* Every runtime mapping lies between two PROT_NONE guard pages: a sample whose stores run past its
 * object faults at a guard instead of overwriting the runtime's control state (cq-wx6s: 114 spun in
 * its fault handler once a store run had cleared C->in). */
static void *cqd_map(size_t n, int shared) {
    size_t pg = (size_t)sysconf(_SC_PAGESIZE);
    n = (n + pg - 1) / pg * pg;
    char *p = mmap(0, n + 2 * pg, PROT_READ | PROT_WRITE, MAP_ANON | (shared ? MAP_SHARED : MAP_PRIVATE), -1, 0);
    if (p == MAP_FAILED) { perror("cqd: mmap"); _exit(2); }
    mprotect(p, pg, PROT_NONE); mprotect(p + pg + n, pg, PROT_NONE);
    return p + pg;
}
__attribute__((constructor(101))) static void cqd_init(void) {
    if (S) return;
    S = cqd_map(sizeof *S, 0); B = cqd_map(sizeof *B, 0); C = cqd_map(sizeof *C, 0);
    C->hdrcap = CQD_HDR_CAP; C->hang_s = HANG_CPU_S;
    P = cqd_map(4096, 1);
}
/* threads: single-thread collapse (CR rule 24), as cqo_rt.c does (cq-nfv3): the _r forms when some join of
 * the module asks for a result (_thread_names). */
int __cqd_pthread_create(pthread_t *t, const pthread_attr_t *a, void *(*fn)(void *), void *arg) {
    (void)t; (void)a;
    fn(arg);
    return 0;
}
int __cqd_pthread_join(pthread_t t, void **ret) { (void)t; (void)ret; return 0; }
int __cqd_pthread_create_r(pthread_t *t, const pthread_attr_t *a, void *(*fn)(void *), void *arg) {
    (void)a;
    *t = (pthread_t)(uintptr_t)fn(arg);
    return 0;
}
int __cqd_pthread_join_r(pthread_t t, void **ret) {
    if (ret) *ret = (void *)(uintptr_t)t;
    return 0;
}
int __cqd_pthread_detach(pthread_t t) { (void)t; return 0; }
static void cqd_out(const char *fmt, ...) {
    if (S->len > sizeof S->buf - 256) return;
    va_list ap; va_start(ap, fmt);
    int n = vsnprintf(S->buf + S->len, sizeof S->buf - S->len, fmt, ap);
    va_end(ap); if (n > 0) S->len += (size_t)n;
}
void __cqd_p(int site, uint64_t a0, uint64_t a1, uint64_t b0, uint64_t b1, uint64_t c0, uint64_t c1,
             uint64_t r0, uint64_t r1) {
    if (S->pcount[site & 0xffff] >= CAP) return; S->pcount[site & 0xffff]++;
    cqd_out("p %d %016llx %016llx %016llx %016llx %016llx %016llx %016llx %016llx\n", site, (unsigned long long)a0, (unsigned long long)a1,
            (unsigned long long)b0, (unsigned long long)b1, (unsigned long long)c0, (unsigned long long)c1,
            (unsigned long long)r0, (unsigned long long)r1);
}
/* The object table: base, size, allocation site (an alloca's static id; 0 for globals, heap blocks
 * and driver objects) and the object's serial, its provenance (cq-kr9h): every registration gets a
 * fresh serial (from 1, per sample), a global the static id GID0 + its index. A new object of positive
 * size replaces every object it overlaps, and a zero-size object strictly inside it: the memory was
 * reused, the old one is dead. A zero-size object takes no memory, so natively it lies at the base of
 * the object allocated before it (117 with nq = 0: bool x[0] after c[t]); it replaces nothing but an
 * earlier zero-size object of its own site at the same address (a loop's alloca, 991), and coexists
 * with the object at its address (cq-s8cf, cq-x9cz). Which object an access means: the object with
 * the greatest base at or below its root; where several objects share that base, the one whose serial
 * is the root's provenance, which the instrumentation carries beside every pointer at run time (an
 * alloca's or a heap block's registration, a global's id, through GEPs and casts, phi, select, a
 * pointer stored and loaded again, call arguments and return values; Instrumenter.site_id). A root of
 * unknown provenance there, or one whose object is gone, is no decision: the sample ends as
 * "ambiguous" and the checker stops with an internal error, never a preference (cq-kr9h). */
static uint32_t cqd_reg(uintptr_t b, uint64_t size, uint32_t site, uint32_t serial) {
    cqd_init();
    if (!b) return 0;
    int j = 0;
    for (int i = 0; i < S->nob; i++) {
        uintptr_t o = S->ob[i]; uint64_t t = S->os[i];
        int dead = size ? (t ? (o < b + size && b < o + t) : (b < o && o < b + size))
                        : (!t && o == b && S->osite[i] == site);
        if (!dead) { S->ob[j] = o; S->os[j] = t; S->oi[j] = S->oi[i]; S->osite[j] = S->osite[i]; j++; }
    }
    S->nob = j;
    if (!serial) serial = S->serial < GID0 - 1 ? ++S->serial : 0;
    if (S->nob < NOBJ) { S->ob[S->nob] = b; S->os[S->nob] = size; S->oi[S->nob] = serial; S->osite[S->nob] = site; S->nob++; }
    else serial = 0;
    return serial;
}
void __cqd_reg(void *p, uint64_t size) { cqd_reg((uintptr_t)p, size, 0, 0); }
uint32_t __cqd_regs(void *p, uint64_t size) { return cqd_reg((uintptr_t)p, size, 0, 0); }
void __cqd_regg(void *p, uint64_t size, uint32_t gid) { cqd_reg((uintptr_t)p, size, 0, gid); }
uint32_t __cqd_rega(void *p, uint64_t size, uint32_t site) { return cqd_reg((uintptr_t)p, size, site, 0); }
/* a pointer stored to memory keeps its provenance there; a load of the same address gets it back only
 * when it reads the same pointer value (else 0, unknown: written by other means since) */
static size_t cqd_ph(uintptr_t a) { return (size_t)(((a >> 3) * 0x9E3779B97F4A7C15ULL) >> 52) & (NPT - 1); }
void __cqd_pst(void *a, void *v, uint32_t id) {
    uintptr_t k = (uintptr_t)a; size_t h = cqd_ph(k);
    for (int n = 0; n < NPT; n++, h = (h + 1) & (NPT - 1)) {
        if (S->pta[h] == k) { S->ptv[h] = (uintptr_t)v; S->pti[h] = id; return; }
        if (!S->pta[h]) {
            if (S->ptn >= NPT / 4 * 3) return;
            S->pta[h] = k; S->ptv[h] = (uintptr_t)v; S->pti[h] = id; S->ptn++;
            return;
        }
    }
}
/* va_start(ap) on x86-64 SysV. The caller's outgoing arguments decide what the callee may read: __cqd_vacall
 * (before each call of a variadic function) records the registers its arguments take (gp: general registers,
 * sse: vector registers) and the bytes they put in the overflow area, as the oracle's variadicStackBytes does.
 * The register save area is one object as large as the registers passed (the gp slots, or through the last sse
 * slot when sse registers were passed), so a va_arg past the passed arguments leaves it (C undefined,
 * cq-for9u); the overflow area at ap+8 is an object of the bytes passed. Each pointer stored in the va_list
 * carries its serial, so a va_arg load through it is placed in that object and not in the nearest object
 * below (cq-1jvr6); va_copy copies both (cq-for9u). */
uint32_t __cqd_pld(void *a, void *v);
static uint64_t cqd_vg, cqd_vs, cqd_vo;
void __cqd_vacall(uint64_t gp, uint64_t sse, uint64_t ovf) { cqd_vg = gp; cqd_vs = sse; cqd_vo = ovf; }
void __cqd_vastart(void *ap) {
    void *regs, *ovf;
    memcpy(&ovf, (char *)ap + 8, sizeof ovf);
    memcpy(&regs, (char *)ap + 16, sizeof regs);
    uint32_t id = cqd_reg((uintptr_t)regs, cqd_vs ? 48 + 16 * cqd_vs : 8 * cqd_vg, 0, 0);
    __cqd_pst((char *)ap + 16, regs, id);
    if (cqd_vo) {
        uint32_t oid = cqd_reg((uintptr_t)ovf, cqd_vo, 0, 0);
        __cqd_pst((char *)ap + 8, ovf, oid);
    }
}
void __cqd_vacopy(void *dst, void *src) {
    for (int o = 8; o <= 16; o += 8) {
        void *v; memcpy(&v, (char *)src + o, sizeof v);
        uint32_t id = __cqd_pld((char *)src + o, v);
        __cqd_pst((char *)dst + o, v, id);
    }
}
uint32_t __cqd_pld(void *a, void *v) {
    uintptr_t k = (uintptr_t)a; size_t h = cqd_ph(k);
    for (int n = 0; n < NPT && S->pta[h]; n++, h = (h + 1) & (NPT - 1))
        if (S->pta[h] == k) return S->ptv[h] == (uintptr_t)v ? S->pti[h] : 0;
    return 0;
}
static void cqd_finish(const char *how, int code);
static void cqd_stop(const char *how, int code);
static int cqd_find0(uintptr_t r, uint32_t id);
/* A root one past the end of object A is also the base of the object B placed after it. When the root's
 * provenance names an object that ends at the root and the access lies inside it, that object is meant
 * (LLVM: the pointer is based on A), as the oracle's access_obj has it (cq-985fi). */
static int cqd_find(uintptr_t r, uint32_t id, uintptr_t addr, uint64_t n) {
    int best = cqd_find0(r, id);
    if (id && best >= 0 && S->ob[best] == r)
        for (int i = 0; i < S->nob; i++)
            if (S->oi[i] == id && S->ob[i] + S->os[i] == r && addr >= S->ob[i] && addr + n <= r) return i;
    /* a root of unknown provenance past every object's end is memory the table does not know (a host image's data:
     * a VTT entry into libc++'s construction vtables), not an access past the object below it */
    if (!id && best >= 0 && r > S->ob[best] + S->os[best]) return -1;
    return best;
}
static int cqd_find0(uintptr_t r, uint32_t id) {
    int best = -1, nbest = 0, match = -1;
    for (int i = 0; i < S->nob; i++) {
        if (S->ob[i] > r) continue;
        if (best < 0 || S->ob[i] > S->ob[best]) { best = i; nbest = 1; match = id && S->oi[i] == id ? i : -1; }
        else if (S->ob[i] == S->ob[best]) { best = i; nbest++; if (id && S->oi[i] == id) match = i; }
    }
    if (nbest < 2) return best;
    if (match >= 0) return match;
    if (id)                        /* the root's object lies below the shared base (one past its end) */
        for (int i = 0; i < S->nob; i++)
            if (S->oi[i] == id && S->ob[i] <= r) return i;
    cqd_out("A %llx %u\n", (unsigned long long)r, id);
    C->in = 0;
    cqd_stop("ambiguous", -1);
    return best;
}
static void cqd_trip(int l, long long n) { if (S->tc[l] < CAP) { S->tc[l]++; cqd_out("t %d %lld\n", l, n); } }
static void cqd_stop(const char *how, int code) {
    cqd_finish(how, code);
    siglongjmp(C->jb, 1);
}
/* A mem site, before its access. One outside its object ends the sample here, before the access
 * (cq-ir5z): what a store past the object would overwrite, and what a load past it would read, depend
 * on the memory layout, not on the input. Its record is written past the per-site cap. An address
 * under no known object only makes the worker dirty. */
void __cqd_m(int site, void *root, void *addr, uint64_t nbytes, uint32_t id) {
    int best = cqd_find((uintptr_t)root, id, (uintptr_t)addr, nbytes);
    long long off = best < 0 ? 0 : (long long)((intptr_t)addr - (intptr_t)S->ob[best]);
    int out = best >= 0 && (off < 0 || (unsigned long long)off + nbytes > S->os[best]);
    if (out) {
        cqd_out("m %d %lld %llu %llu\n", site, off, (unsigned long long)S->os[best], (unsigned long long)nbytes);
        C->in = 0;
        cqd_stop("oob", site);
    }
    if (best < 0) C->dirty = 1;
    if (S->mcount[site & 0xffff] >= CAP) return;
    S->mcount[site & 0xffff]++;
    if (best < 0) { cqd_out("m %d ? ? ?\n", site); return; }
    cqd_out("m %d %lld %llu %llu\n", site, off, (unsigned long long)S->os[best], (unsigned long long)nbytes);
}
/* A memory intrinsic's destination or source range, before it is accessed: past its object, the sample ends
 * here as "oob" with code -1 (no mem site); under no known object, the worker is dirty. */
void __cqd_mi(void *root, void *dst, uint64_t n, uint32_t id) {
    if (!n) return;
    int best = cqd_find((uintptr_t)root, id, (uintptr_t)dst, n);
    if (best < 0) { C->dirty = 1; return; }
    long long off = (long long)((intptr_t)dst - (intptr_t)S->ob[best]);
    if (off < 0 || (unsigned long long)off + n > S->os[best]) {
        cqd_out("mi %lld %llu %llu\n", off, (unsigned long long)S->os[best], (unsigned long long)n);
        C->in = 0;
        cqd_stop("oob", -1);
    }
}
/* A C string's length, before a library string function reads it: no NUL inside its object ends
 * the sample here as "oob" with code -1, as a memory intrinsic past its object does (cq-z8gj). */
uint64_t __cqd_ms(void *root, const char *p, uint32_t id) {
    int best = cqd_find((uintptr_t)root, id, (uintptr_t)p, 1);
    if (best < 0) { C->dirty = 1; return strlen(p); }
    long long off = (long long)((intptr_t)p - (intptr_t)S->ob[best]);
    const char *e = (off >= 0 && (unsigned long long)off < S->os[best])
                    ? memchr(p, 0, (size_t)(S->os[best] - (unsigned long long)off)) : 0;
    if (!e) {
        cqd_out("mi %lld %llu %llu\n", off, (unsigned long long)S->os[best], 1ULL);
        C->in = 0;
        cqd_stop("oob", -1);
    }
    return (uint64_t)(e - p);
}
/* a function entry: a recursion has no loop header, and its budget is the same number (204's depth 2^32);
 * the budget is a sample's: the setup (static constructors included) runs outside one, with no jump target */
void __cqd_fn(void) { if (++S->calls > C->hdrcap && C->in) cqd_stop("timeout", SIGALRM); }
void __cqd_hdr(int l, bool be) {
    if (++S->hdrs > C->hdrcap && C->in) cqd_stop("timeout", SIGALRM);
    if (!be || !S->has[l]) { if (S->has[l]) cqd_trip(l, S->cnt[l]); S->cnt[l] = 1; S->has[l] = 1; }
    else S->cnt[l]++;
    S->ent[l] = 1;
}
void __cqd_ctx(int l) {
    if (S->ctx[l] && !S->ent[l]) cqd_trip(l, 0);
    S->ctx[l] = 1; S->ent[l] = 0;
}
static void cqd_finish(const char *how, int code) {
    if (S->done) return; S->done = 1;
    for (int l = 0; l < NLOOP; l++) {
        if (S->has[l]) cqd_trip(l, S->cnt[l]);
        if (S->ctx[l] && !S->ent[l]) cqd_trip(l, 0);
    }
    cqd_out("E %s %d %lld\n", how, code, S->hdrs);
    size_t o = 0; while (o < S->len) { ssize_t w = write(C->out_fd, S->buf + o, S->len - o); if (w <= 0) break; o += (size_t)w; }
}
static void cqd_sig(int s) {
    if (!C->in) {
        if (s == SIGPROF) return;     /* the hang guard's timer, fired after its sample ended */
        _exit(0);                     /* a fault outside a sample (its state was overwritten): returning
                                       * would re-run the faulting instruction forever */
    }
    C->in = 0;
    if (s != SIGFPE) C->dirty = 1;
    /* the hang guard (HANG_CPU_S of CPU time): the checker raises ProbeError, never an outcome */
    cqd_stop(s == SIGPROF ? "hang" : "signal", s);
}
/* an `unreachable` instruction reached: C undefined as LLVM defines it, so the sample ends here and is outside the
 * domain (CLAUDE.md Domain, cq-by8qu) */
void __cqd_ub(void) { C->in = 0; cqd_stop("ub", -1); }
/* cq-yd85w (CR rule 16 noreturn: abort, _Exit, __builtin_trap, __assert_fail end the program; DECISIONS cq-tdqrq): such a
 * call ends the sample in the domain, "abort" (abort, a trap, a failed assert) or "exit" (_exit, _Exit, which skip atexit),
 * as the C program ends there; a signal elsewhere (a trapping division) stays "signal" */
void __cqd_end(int abrt, int code) { C->in = 0; cqd_stop(abrt ? "abort" : "exit", code); }
static void cqd_atexit(void) { if (C->in) { C->in = 0; cqd_finish("exit", 0); } }

/* main's frame and everything above it (the setup's locals, which a sample may be passed) */
static char *cqd_ms_lo, *cqd_ms_save; static size_t cqd_ms_n;
/* the main image's writable segments, saved after the setup */
#define NSEG 4
static struct { char *p; char *save; unsigned long n; } cqd_seg[NSEG]; static int cqd_nseg;
static void cqd_snapshot(void) {
    const char *names[] = {"__DATA", "__DATA_DIRTY"};
    for (unsigned i = 0; i < sizeof names / sizeof *names; i++) {
        unsigned long n = 0;
        char *p = (char *)getsegmentdata(&_mh_execute_header, names[i], &n);
        if (!p || !n) continue;
        cqd_seg[cqd_nseg].p = p; cqd_seg[cqd_nseg].n = n;
        cqd_seg[cqd_nseg].save = cqd_map(n, 0);
        memcpy(cqd_seg[cqd_nseg].save, p, n);
        cqd_nseg++;
    }
}
static void cqd_restore(void) {
    /* the segment table itself lives in __DATA: copy it out first */
    int ns = cqd_nseg; char *p[NSEG], *s[NSEG]; unsigned long n[NSEG];
    for (int i = 0; i < ns; i++) { p[i] = cqd_seg[i].p; s[i] = cqd_seg[i].save; n[i] = cqd_seg[i].n; }
    char *mlo = cqd_ms_lo, *msave = cqd_ms_save; size_t mn = cqd_ms_n;
    for (int i = 0; i < ns; i++) memcpy(p[i], s[i], n[i]);
    memcpy(mlo, msave, mn);
    S->len = B->len; S->nob = B->nob; S->done = 0; S->hdrs = 0; S->calls = 0;
    memcpy(S->pcount, B->pcount, NS_USED); memcpy(S->mcount, B->mcount, NS_USED);
    memcpy(S->ocount, B->ocount, NS_USED);
    memcpy(S->cnt, B->cnt, NL_USED * sizeof *S->cnt); memcpy(S->has, B->has, NL_USED);
    memcpy(S->ctx, B->ctx, NL_USED); memcpy(S->ent, B->ent, NL_USED); memcpy(S->tc, B->tc, NL_USED);
    memcpy(S->ob, B->ob, (size_t)B->nob * sizeof *S->ob); memcpy(S->os, B->os, (size_t)B->nob * sizeof *S->os);
    memcpy(S->oi, B->oi, (size_t)B->nob * sizeof *S->oi);
    memcpy(S->osite, B->osite, (size_t)B->nob * sizeof *S->osite);
    S->serial = B->serial;
    if (S->ptn || B->ptn) {
        memcpy(S->pta, B->pta, sizeof S->pta); memcpy(S->ptv, B->ptv, sizeof S->ptv);
        memcpy(S->pti, B->pti, sizeof S->pti); S->ptn = B->ptn;
    }
    memcpy(S->buf, B->buf, B->len);
}
void cqd_load(void *dst, size_t n, const char *hex) {
    unsigned char b[16] = {0}; size_t len = strlen(hex);
    if (len > 2 && hex[0] == '0' && (hex[1] == 'x' || hex[1] == 'X')) { hex += 2; len -= 2; }
    for (size_t i = 0; i < len && i < 32; i++) {
        char c = hex[len - 1 - i]; int v = (c >= '0' && c <= '9') ? c - '0' : (c | 32) - 'a' + 10;
        b[i / 2] |= (unsigned char)(v << (4 * (i % 2)));
    }
    memcpy(dst, b, n);
}

typedef void (*cqd_call_fn)(int call, char **tok);
static cqd_call_fn cqd_callee;
/* Every sample's call runs on the same dedicated stack (STACK bytes between two guard pages), so
 * what lies above a sample's frames is the same for every sample and in every environment: a store
 * running up the stack faults at the same place each time. */
#define STACK (8 << 20)
static char *cqd_stack_top, *cqd_stack_lo;
/* a fresh, zeroed sample stack: what an uninitialized read of the stack sees does not depend on an
 * earlier sample of the same worker (cq-z8gj) */
static void cqd_stack_fresh(void) {
    if (mmap(cqd_stack_lo, STACK, PROT_READ | PROT_WRITE, MAP_ANON | MAP_PRIVATE | MAP_FIXED, -1, 0) == MAP_FAILED) {
        perror("cqd: mmap stack"); _exit(2); }
}
static void cqd_stack_init(void) {
    long pg = sysconf(_SC_PAGESIZE);
    char *m = mmap(0, STACK + 2 * pg, PROT_READ | PROT_WRITE, MAP_ANON | MAP_PRIVATE, -1, 0);
    if (m == MAP_FAILED) { perror("cqd: mmap stack"); _exit(2); }
    mprotect(m, pg, PROT_NONE);
    /* above the top: no mapping, so a store running up the stack faults with SIGSEGV as past the
     * main thread's stack (a PROT_NONE page would give SIGBUS) */
    munmap(m + pg + STACK, pg);
    cqd_stack_lo = m + pg;
    cqd_stack_top = m + pg + STACK;
}
static void cqd_call_sample(void) { cqd_callee(atoi(C->tok[0]), C->tok + 1); }
__attribute__((noinline)) static void cqd_on_stack(char *top, void (*fn)(void)) {
    __asm__ volatile("movq %%rsp, %%rbx\n\t"
                     "movq %0, %%rsp\n\t"
                     "callq *%1\n\t"
                     "movq %%rbx, %%rsp\n\t"
                     : : "r"(top), "r"(fn)
                     : "rax", "rbx", "rcx", "rdx", "rsi", "rdi", "r8", "r9", "r10", "r11", "memory", "cc",
                       "xmm0", "xmm1", "xmm2", "xmm3", "xmm4", "xmm5", "xmm6", "xmm7", "xmm8", "xmm9",
                       "xmm10", "xmm11", "xmm12", "xmm13", "xmm14", "xmm15");
}

static void cqd_worker(cqd_call_fn call, long from) {
    int sigs[] = {SIGSEGV, SIGFPE, SIGBUS, SIGILL, SIGALRM, SIGABRT, SIGTRAP, SIGPROF};
    for (unsigned i = 0; i < sizeof sigs / sizeof *sigs; i++) signal(sigs[i], cqd_sig);
    atexit(cqd_atexit);
    for (long k = from; k < C->nlines; k++) {
        *P = k;
        cqd_restore();
        C->dirty = cqd_isolate;
        C->cur = k;
        char *tok[64]; int nt = 0; char *sv = 0;
        for (char *t = strtok_r(C->lines[k], " \n", &sv); t && nt < 64; t = strtok_r(0, " \n", &sv)) tok[nt++] = t;
        C->tok = tok; C->ntok = nt;
        if (nt < 1) continue;
        cqd_out("S %ld\n", k);
        if (k > from) cqd_stack_fresh();
        fesetenv(&C->fenv0);
        struct itimerval it = {{0, 0}, {C->hang_s, 0}};
        if (sigsetjmp(C->jb, 1) == 0) {
            C->in = 1;
            setitimer(ITIMER_PROF, &it, 0);
            cqd_on_stack(cqd_stack_top, cqd_call_sample);
            C->in = 0;
            cqd_finish("exit", 0);
        }
        C->in = 0;
        struct itimerval z = {{0, 0}, {0, 0}};
        setitimer(ITIMER_PROF, &z, 0);
        if (!C->dirty) {
            struct rusage ru; getrusage(RUSAGE_SELF, &ru);
            if (ru.ru_maxrss > (long)CQD_RSS_CAP) C->dirty = 1;     /* bytes on Darwin */
        }
        if (C->dirty) _exit(0);
    }
    _exit(0);
}

/* After the driver's setup: serve batches until stdin ends. */
void cqd_serve(cqd_call_fn call) {
    cqd_init();
    int out = dup(1);
    int dn = open("/dev/null", O_WRONLY); dup2(dn, 1); dup2(dn, 2);
    C->out_fd = out;
    cqd_callee = call;
    cqd_stack_init();
    fegetenv(&C->fenv0);
    memcpy(B, S, offsetof(cqd_state, buf)); memcpy(B->buf, S->buf, S->len);
    cqd_ms_lo = (char *)__builtin_frame_address(0) + 16;     /* above our return address */
    cqd_ms_n = (size_t)((char *)pthread_get_stackaddr_np(pthread_self()) - cqd_ms_lo);
    cqd_ms_save = cqd_map(cqd_ms_n, 0); memcpy(cqd_ms_save, cqd_ms_lo, cqd_ms_n);
    cqd_snapshot();
    char *line = malloc(1 << 16);
    while (fgets(line, 1 << 16, stdin)) {
        long n = 0, hang = HANG_CPU_S;
        long long cap = CQD_HDR_CAP;
        if (sscanf(line, "B %ld %lld %ld", &n, &cap, &hang) < 1) continue;
        C->hdrcap = cap; C->hang_s = hang;
        /* the batch lives in mappings of its own, never on the heap, so a worker forked for a
         * sample finds the heap as the setup left it, whatever the batch (cq-z8gj) */
        if (n > C->cap) {
            if (C->lines) munmap(C->lines, (size_t)C->cap * sizeof *C->lines);
            C->cap = n;
            C->lines = mmap(0, (size_t)n * sizeof *C->lines, PROT_READ | PROT_WRITE, MAP_ANON | MAP_PRIVATE, -1, 0);
            if (C->lines == MAP_FAILED) { perror("cqd: mmap"); _exit(2); }
        }
        C->nlines = 0;
        for (long i = 0; i < n; i++) {
            if (!fgets(line, 1 << 16, stdin)) _exit(3);
            size_t len = strlen(line) + 1;
            if (!C->narena || C->used + len > C->arena_n[C->narena - 1]) {
                if (C->narena == 1024) { fputs("cqd: batch too large\n", stderr); _exit(2); }
                size_t sz = len > (1 << 22) ? len : (1 << 22);
                char *a = mmap(0, sz, PROT_READ | PROT_WRITE, MAP_ANON | MAP_PRIVATE, -1, 0);
                if (a == MAP_FAILED) { perror("cqd: mmap"); _exit(2); }
                C->arena[C->narena] = a; C->arena_n[C->narena] = sz; C->narena++; C->used = 0;
            }
            char *dst = C->arena[C->narena - 1] + C->used;
            memcpy(dst, line, len); C->used += len;
            C->lines[C->nlines++] = dst;
        }
        long next = 0;
        while (next < C->nlines) {
            *P = next;
            pid_t pid = fork();
            if (pid < 0) { perror("cqd: fork"); _exit(2); }
            if (pid == 0) cqd_worker(call, next);
            int st = 0; while (waitpid(pid, &st, 0) < 0) {}
            long k = *P;
            next = (k >= next && k < C->nlines) ? k + 1 : next + 1;
        }
        for (int i = 0; i < C->narena; i++) munmap(C->arena[i], C->arena_n[i]);
        C->narena = 0; C->used = 0;
        static const char done[] = "D\n";
        if (write(out, done, 2) != 2) _exit(2);
    }
    _exit(0);
}
"""


@dataclass
class Site:
    id: int
    fn: str
    inst: str
    kind: str                     # div shift fsh fptoi fpres frem minmax ctz abs angle mem
    op: str                       # opcode or callee
    types: List[str]              # operand types (scalar element types)
    width: int = 0                # integer width W of the row (div, shift, fsh, ctz, abs)
    to_bits: int = 0              # fptoi destination width
    to_signed: bool = False
    consts: Dict[int, Optional[int]] = field(default_factory=dict)   # operand slot -> constant bits
    classical: bool = False       # mem: the address depends on no quantum value (ClassicalValues)

    def key(self) -> str:
        return f"{self.fn}: {self.inst}"


@dataclass
class Loop:
    id: int
    fn: str
    header: str
    parent: Optional[int]
    blocks: Set[str]

    def key(self) -> str:
        """T1 (cq-mia): "<fn>:<header>", fn without "@", the header label as an operand."""
        return f"{self.fn[1:]}:{self.header}"


# The C library's memory functions whose accessed ranges are n bytes (cq-z8gj): name -> (the first
# pointer's argument index, (the second's,) or () ), and the index of n.
_LIB_N = {"@memcpy": (0, (1,)), "@memmove": (0, (1,)), "@memcmp": (0, (1,)), "@bcmp": (0, (1,)),
          "@memset": (0, ()), "@bzero": (0, ())}
_LIB_N_LEN = {"@memcpy": 2, "@memmove": 2, "@memcmp": 2, "@bcmp": 2, "@memset": 2, "@bzero": 1}
_LIB_STR = {"@strlen", "@strcpy", "@stpcpy", "@strcat"}
_ALLOC_CALLS = ("@malloc", "@calloc", "@realloc", "@aligned_alloc")   # registered heap blocks

_FLAGS = {"nuw", "nsw", "exact", "disjoint", "fast", "nnan", "ninf", "nsz", "arcp", "contract", "afn",
          "reassoc", "nneg", "samesign", "tail", "musttail", "notail"}
_SCALAR_FP = {"half": 16, "bfloat": 17, "float": 32, "double": 64, "x86_fp80": 80}   # 17: bf16 (16 bits)


def _fp_storage(w: int) -> int:
    return 16 if w == 17 else w


def split_type(s: str) -> Tuple[str, str]:
    """(type, rest) for a text that starts with an LLVM type."""
    s = s.strip()
    if s[0] in "<[{":
        close = {"<": ">", "[": "]", "{": "}"}[s[0]]
        depth = 0
        for i, ch in enumerate(s):
            if ch == s[0]:
                depth += 1
            elif ch == close:
                depth -= 1
                if depth == 0:
                    return s[:i + 1], s[i + 1:].strip()
    m = re.match(r'(%"[^"]*"|[^\s,]+)', s)  # a quoted type name may hold spaces: %"class.A::(anonymous namespace)::B"
    t = m.group(1)
    return t, s[len(t):].strip()


def vec_of(ty: str) -> Tuple[int, str]:
    m = re.fullmatch(r"<\s*(\d+)\s+x\s+(\S+)\s*>", ty)
    return (int(m.group(1)), m.group(2)) if m else (0, ty)


def int_width(ty: str) -> int:
    m = re.fullmatch(r"i(\d+)", ty)
    return int(m.group(1)) if m else 0


def const_bits(ty: str, v: str) -> Optional[int]:
    """The bit pattern of a scalar constant operand, or None when v is not a constant."""
    v = v.strip()
    if v.startswith("%") or v.startswith("@"):
        return None
    w = int_width(ty)
    if w:
        if v in ("true", "false"):
            return 1 if v == "true" else 0
        if re.fullmatch(r"-?\d+", v):
            return int(v) & ((1 << w) - 1)
        if v in ("poison", "undef", "zeroinitializer"):
            return 0
        return None
    if ty in _SCALAR_FP:
        if v.startswith("0xK"):
            return int(v[3:], 16)
        if v.startswith("0xH") or v.startswith("0xR"):
            return int(v[3:], 16)
        if v.startswith("0x"):
            b = int(v[2:], 16)
            if ty == "float":       # LLVM prints float constants as the double pattern
                return f32_bits(struct.unpack("<d", struct.pack("<Q", b))[0])
            return b
        try:
            x = float(v)
        except ValueError:
            return None
        return {16: lambda: struct.unpack("<H", struct.pack("<e", x))[0], 17: lambda: f32_bits(x) >> 16,
                32: lambda: f32_bits(x),
                64: lambda: f64_bits(x), 80: lambda: f80_from_float(x)}[_SCALAR_FP[ty]]()
    return None


def _operand_pairs(text: str) -> List[Tuple[str, str]]:
    """(type, value) of each call argument or typed operand."""
    out = []
    for a in D.split_operands(text):
        ty, rest = split_type(a)
        val = rest.split()[-1] if rest.split() else ""
        out.append((ty, val))
    return out


class ClassicalValues:
    """Which SSA values of the .O1.ll depend on no quantum value (cq-q9hd), so that a memory site
    whose address is classical is told from a QROM/QRAM or fat-pointer access.

    A value is classical when its backward slice reaches no quantum source. Sources are judged
    conservatively (unknown counts as quantum): a constant, a global's address, an alloca and a
    `cq_measure_*` result are classical; a parameter is classical when its function's address is
    never taken, it has at least one caller (a drivers.txt call or a direct call in the module), no
    drivers.txt call passes a quantum argument there, and every direct call in the module passes a
    classical value there (the greatest fixpoint over the call graph, cq-y10d: a callee's pointer
    parameter fed by the caller's alloca is a classical address); a load is classical when its
    address is and every root of that address is a `constant` global or a `readonly` parameter of
    a function the drivers call directly and nothing in the module references (its pointee is
    driver data); `malloc` and its kin and the value-only `llvm.*` intrinsics pass their operands
    through. Every other call result, `cq_theta_*` included, is quantum."""

    _THROUGH = {"add", "sub", "mul", "udiv", "sdiv", "urem", "srem", "shl", "lshr", "ashr", "and", "or",
                "xor", "fadd", "fsub", "fmul", "fdiv", "frem", "fneg", "icmp", "fcmp", "trunc", "zext",
                "sext", "fptrunc", "fpext", "fptoui", "fptosi", "uitofp", "sitofp", "ptrtoint", "inttoptr",
                "bitcast", "addrspacecast", "getelementptr", "select", "freeze", "extractvalue",
                "insertvalue", "extractelement", "insertelement", "shufflevector"}
    _ALLOC = {"@malloc", "@calloc", "@realloc", "@aligned_alloc"}

    def __init__(self, mod: D.Module, spec: Optional[DriverSpec]):
        self.mod = mod
        quantum: Dict[str, List[bool]] = {}
        for call in (spec.calls if spec is not None else []):
            fn = "@" + call["fn"].lstrip("@")
            flags = [a["quantum"] for a in call["args"]]
            prev = quantum.get(fn)
            quantum[fn] = flags if prev is None else [x or y for x, y in zip(prev, flags)]
        referenced: Set[str] = set()      # every global named anywhere, direct callees included
        taken: Set[str] = set()           # named other than as the callee of a direct call
        sites: Dict[str, List[Tuple[D.Function, D.Inst]]] = {}
        for f in mod.functions.values():
            for ins in f.insts():
                named = D._RE_GLOBAL.findall(ins.text)
                referenced |= set(named)
                if ins.op == "call":
                    if ins.callee in mod.functions:
                        sites.setdefault(ins.callee, []).append((f, ins))
                    for a in ins.call_args:
                        taken |= set(D._RE_GLOBAL.findall(a))
                    if ins.callee is None:
                        taken |= set(named)
                else:
                    taken |= set(named)
        for line in mod.globals.values():
            named = set(D._RE_GLOBAL.findall(line.split("=", 1)[1] if "=" in line else ""))
            referenced |= named
            taken |= named
        self.entry = {fn: flags for fn, flags in quantum.items() if fn not in referenced}
        # classical parameters: start from every candidate, drop those some call site feeds a
        # non-classical value, until nothing changes
        self.cparams: Set[Tuple[str, int]] = set()
        for fn, f in mod.functions.items():
            if fn in taken or (fn not in quantum and fn not in sites):
                continue
            flags = quantum.get(fn, [])
            for i, (ty, _) in enumerate(f.params):
                if ty != "..." and not (i < len(flags) and flags[i]):
                    self.cparams.add((fn, i))
        changed = True
        while changed:
            changed = False
            for fn, i in sorted(self.cparams):
                for g, ins in sites.get(fn, []):
                    if i >= len(ins.call_args) or not all(
                            self.classical(g, r) for r in self._locals(g, ins.call_args[i])):
                        self.cparams.discard((fn, i))
                        changed = True
                        break

    def _locals(self, f: D.Function, text: str) -> List[str]:
        """The locals an operand text reads: a module type name that is no local of f is skipped."""
        return [r for r in D.locals_in(text)
                if r not in self.mod.types or r in f.defs or f.param_index(r) is not None]

    def _param_classical(self, f: D.Function, v: str) -> bool:
        i = f.param_index(v)
        return i is not None and (f.name, i) in self.cparams

    def _entry_param_classical(self, f: D.Function, v: str) -> bool:
        i = f.param_index(v)
        flags = self.entry.get(f.name)
        return i is not None and flags is not None and i < len(flags) and not flags[i]

    def _memory_classical(self, f: D.Function, ptr: str) -> bool:
        roots = D.pointer_roots(f, ptr)
        for r in roots:
            if r.startswith("@"):
                line = self.mod.globals.get(r, "")
                if not re.search(r"=.*\bconstant\b", D.strip_comment(line)):
                    return False
            elif not (self._entry_param_classical(f, r) and "readonly" in f.params[f.param_index(r)][0]):
                return False
        return bool(roots)

    def classical(self, f: D.Function, v: str) -> bool:
        seen: Set[str] = set()
        work = [v]
        while work:
            x = work.pop()
            if not x.startswith("%") or x in seen:
                continue
            seen.add(x)
            d = f.defs.get(x)
            if d is None:
                if not self._param_classical(f, x):
                    return False
                continue
            if d.op == "alloca":
                continue
            if d.op == "phi":
                for val in re.findall(r"\[\s*([^,\]]+?)\s*,\s*%[^\]]*\]", d.text):
                    work += self._locals(f, val)
                continue
            if d.op in self._THROUGH:
                work += d.refs()
                continue
            if d.op == "load":
                p = d.operands[1].split()[-1]
                if not self._memory_classical(f, p):
                    return False
                work.append(p)
                continue
            if d.op == "call" and d.callee:
                c = d.callee
                if c.startswith("@cq_measure_"):
                    continue
                if c in self._ALLOC or (c.startswith("@llvm.") and not re.search(r"load|gather|expand", c)):
                    for a in d.call_args:
                        work += self._locals(f, a)
                    continue
            return False
        return True


class IrreducibleCycle(RuntimeError):
    """The trip counters take natural loops: the C side of an irreducible program is natural_cycles' first."""


def _indirectbr_chain(text: str, mod: D.Module) -> str:
    """Each indirectbr of the module as an equality chain over its destinations' addresses (the same program:
    an address that is no destination is undefined behaviour), `br` terminators being all fix-irreducible reads."""
    for f in mod.functions.values():
        for ins in [i for i in f.insts() if i.op == "indirectbr"]:
            at = ins.text.split(",", 1)[0].split()[-1]
            dests = list(dict.fromkeys(ins.successors()))
            tag = f"cqi.{ins.index}"
            chain, phis = [], []
            for k, d in enumerate(dests):
                if k + 1 == len(dests):
                    chain.append(f"  br label {d}")
                else:
                    addr = f"blockaddress({f.name}, {d})"
                    chain += [f"  %{tag}.t{k} = icmp eq ptr {at}, {addr}", f"  br i1 %{tag}.t{k}, label {d}, label %{tag}.b{k + 1}"]
                if k + 1 < len(dests):
                    chain.append(f"{tag}.b{k + 1}:")
                if k:
                    phis.append((d, f"%{tag}.b{k}"))
            head = text.index(f.header)
            end = text.index("\n}", head)
            body = text[head:end]
            line = next(ln for ln in body.splitlines() if ln.strip().split(";")[0].strip() == ins.text)
            body = body.replace(line, "\n".join(chain), 1)
            for d, pred in phis:
                for phi in f.blocks[d]:
                    if phi.op != "phi":
                        break
                    new = re.sub(r"(\[\s*[^\[\]]*,\s*)" + re.escape(ins.block) + r"(\s*\])", lambda m: m.group(1) + pred + m.group(2), phi.text)
                    body = body.replace(phi.text, new, 1)
            text = text[:head] + body + text[end:]
    return text


def natural_cycles(text: str, work: Path) -> str:
    """CR rule 14 "Irreducible control flow": the module with every cycle a natural loop, by the pipeline's own LLVM
    pass (`lower-switch,fix-irreducible`), when it has an irreducible cycle, else the module as it is: the C program the
    trip counters read, as the lowered program's K-loops read it."""
    scan = work / "irreducible.scan.ll"
    scan.write_text(text)
    mod = D.read_module(scan)
    try:
        for f in mod.functions.values():
            Instrumenter.find_loops(None, f)
        return text
    except IrreducibleCycle:
        pass
    scan.write_text(_indirectbr_chain(text, mod))
    out = work / "irreducible.natural.ll"
    subprocess.run([str(LLVM_BIN / "opt"), "-passes=lower-switch,fix-irreducible", "-S", str(scan), "-o", str(out)], check=True)
    return out.read_text()


class Instrumenter:
    """Rewrites a .O1.ll into the probe build."""

    def __init__(self, mod: D.Module, spec: Optional[DriverSpec] = None):
        self.mod = mod
        self.taint = ClassicalValues(mod, spec)
        self.sites: List[Site] = []
        self.loops: List[Loop] = []
        self.n = 0
        self.alloca_ids: Dict[Tuple[str, str], int] = {}
        self.param_ids: Dict[Tuple[str, str], str] = {}
        self.shadow: Dict[Tuple[str, str], str] = {}     # pointer value -> its provenance (cq-kr9h)
        self.gids: Optional[Dict[str, int]] = None

    # pointer arguments whose allocation site a direct call passes (@__cqd_aid)
    NAID = 64
    GID0 = 0x40000000           # RUNTIME_C: a global's serial is GID0 + its index among the registered

    def alloca_site(self, f: D.Function, v: str) -> str:
        """An alloca's static site id (from 1): the zero-size eviction rule of the object table."""
        return str(self.alloca_ids.setdefault((f.name, v), len(self.alloca_ids) + 1))

    def registered_globals(self) -> List[Tuple[str, str]]:
        """(global, its value type) of every global __cqd_globals registers, in order. An `llvm.`
        global (`@llvm.used`, `@llvm.compiler.used`, `@llvm.global_ctors`: appending, section
        "llvm.metadata") is the linker's list, no object of the program, and has no symbol to take
        the address of (cq-xon8i: a `CQ_K(f, k)` line's `@llvm.used`)."""
        out = []
        for g, line in self.mod.globals.items():
            m = re.search(r"\b(?:global|constant)\s+(.*)$", D.strip_comment(line))
            if not m or "thread_local" in line or D.is_llvm_list(g, line):
                continue
            out.append((g, split_type(m.group(1))[0]))
        return out

    def gid(self, g: str) -> int:
        if self.gids is None:
            self.gids = {name: self.GID0 + k for k, (name, _) in enumerate(self.registered_globals())}
        return self.gids.get(g, 0)

    def site_id(self, f: D.Function, root: Optional[str]) -> str:
        """The provenance of the pointer `root` for the object table (cq-kr9h), as an i32 operand: the
        serial of the object it was derived from, carried at run time beside every pointer value (an
        alloca's or a heap block's registration, a global's id; through GEPs and casts, phi, select,
        a pointer stored to memory and loaded again, the arguments of a direct or indirect call of a
        function of the module and its return value), or 0 (unknown: a pointer an external function
        or the driver hands in, an integer turned pointer without a pointer under it, an aggregate's
        field). It tells apart two objects at one address (a zero-size object at the base of the
        object allocated before it); RUNTIME_C stops with an internal error where it is 0 there."""
        return self.sid(f, root)

    @staticmethod
    def _operand_value(text: str) -> str:
        """The value of a typed operand ("ptr %5", "ptr noundef @g", "ptr getelementptr (...)")."""
        t = text.strip()
        m = re.match(r"^(?:\S+\s+)+?((?:%|@)(?:\"[^\"]*\"|[-A-Za-z$._0-9]+))$", t)
        if m:
            return m.group(1)
        m = re.match(r"^ptr\s+(.*)$", t)
        return m.group(1) if m else t

    def sid(self, f: D.Function, v: Optional[str], depth: int = 0) -> str:
        if not v:
            return "0"
        v = v.strip()
        if v.startswith("@"):
            return str(self.gid(v))
        if not v.startswith("%"):
            g = re.search(r"@(?:\"[^\"]*\"|[-A-Za-z$._0-9]+)", v)     # a constant expression over a global
            return str(self.gid(g.group(0))) if g and v.count("@") == 1 else "0"
        key = (f.name, v)
        if key in self.param_ids:
            return self.param_ids[key]
        if key in self.shadow:
            return self.shadow[key]
        d = f.defs.get(v)
        if d is None or depth > 64:
            return "0"
        if d.op == "getelementptr" and len(d.operands) > 1:
            return self.sid(f, self._operand_value(d.operands[1]), depth + 1)
        if d.op in ("bitcast", "addrspacecast", "freeze") and d.operands:
            loc = D.locals_in(d.operands[0])
            return self.sid(f, loc[-1] if loc else self._operand_value(d.operands[0].split(" to ")[0]), depth + 1)
        if d.op == "inttoptr":
            src = d.refs()
            pv = self._int_provenance(f, src[0]) if src else None
            return self.sid(f, pv, depth + 1) if pv else "0"
        if d.op == "call" and d.callee == "@llvm.ptrmask.p0.i64" and d.call_args:
            return self.sid(f, self._operand_value(d.call_args[0]), depth + 1)
        return "0"

    _RET_PTR = re.compile(r"\bcall\s+(?:[\w.]+(?:\(\d+\))?\s+)*?ptr\s+(?:[@%])")

    def shadowed(self, ins: D.Inst) -> bool:
        """Whether a pointer value `ins` defines carries a provenance of its own (cq-kr9h)."""
        if not ins.dest:
            return False
        rhs = ins.text.split("=", 1)[1].strip()
        if ins.op == "alloca":
            return True
        if ins.op == "phi":
            return bool(re.match(r"phi\s+ptr\s", rhs))
        if ins.op == "select":
            return len(ins.operands) == 3 and ins.operands[0].startswith("i1 ") and ins.operands[1].startswith("ptr ")
        if ins.op == "load":
            return bool(ins.operands) and split_type(re.sub(r"^(?:(?:volatile|atomic)\s+)+", "", ins.operands[0]))[0] == "ptr"
        if ins.op == "call":
            if "musttail" in rhs.split("call", 1)[0] or (ins.callee or "").startswith("@llvm."):
                return False
            return bool(self._RET_PTR.search(ins.text))
        return False

    def provenance(self, f: D.Function, ins: D.Inst, prev: Optional[D.Inst]) -> Tuple[List[str], List[str]]:
        """The lines that carry pointer provenance around `ins` (cq-kr9h): before, after."""
        op = ins.op
        sh = self.shadow.get((f.name, ins.dest)) if ins.dest else None
        if op == "select" and sh:
            return [], [f"{sh} = select {ins.operands[0]}, i32 {self.sid(f, self._operand_value(ins.operands[1]))}, "
                        f"i32 {self.sid(f, self._operand_value(ins.operands[2]))}"]
        if op == "load" and sh:
            return [], [f"{sh} = call i32 @__cqd_pld(ptr {self._operand_value(ins.operands[1])}, ptr {ins.dest})"]
        if op == "store" and len(ins.operands) >= 2:
            vt = re.sub(r"^(?:(?:volatile|atomic)\s+)+", "", ins.operands[0])
            if split_type(vt)[0] != "ptr":
                return [], []
            val = self._operand_value(vt)
            return [], [f"call void @__cqd_pst(ptr {self._operand_value(ins.operands[1])}, ptr {val}, "
                        f"i32 {self.sid(f, val)})"]
        if op == "call" and sh and ins.callee not in _ALLOC_CALLS:
            return ["store i32 0, ptr @__cqd_rid"], [f"{sh} = load i32, ptr @__cqd_rid"]
        if op == "ret" and ins.operands and ins.operands[0].startswith("ptr "):
            if prev is not None and prev.op == "call" and "musttail" in prev.text:
                return [], []
            return [f"store i32 {self.sid(f, self._operand_value(ins.operands[0]))}, ptr @__cqd_rid"], []
        return [], []

    def shadow_phi(self, f: D.Function, ins: D.Inst) -> Optional[str]:
        sh = self.shadow.get((f.name, ins.dest)) if ins.dest else None
        if not sh:
            return None
        rhs = ins.text.split("=", 1)[1].strip()
        body = re.sub(r"^phi\s+ptr\s+", "", rhs)
        inc = []
        for item in D.split_operands(body):
            item = item.strip()
            if not (item.startswith("[") and item.endswith("]")):
                D.unimplemented(f"probe provenance: phi incoming {item!r} in {ins.text}")
            v, b = [x.strip() for x in D.split_operands(item[1:-1])]
            inc.append(f"[ {self.sid(f, v)}, {b} ]")
        return f"{sh} = phi i32 {', '.join(inc)}"

    @staticmethod
    def byval_type(param: str) -> Optional[str]:
        """The pointee type of a byval parameter ("ptr noundef byval({ x86_fp80, x86_fp80 }) align 16
        %0"), or None for any other parameter."""
        m = re.search(r"\bbyval\(", param)
        return D._balanced(param, m.end() - 1).strip() if m else None

    def param_entry(self, f: D.Function) -> List[str]:
        """At `f`'s entry: the allocation site of each pointer parameter, as its caller passed it in
        @__cqd_aid when @__cqd_afn names `f` (a direct call from the module), else 0; @__cqd_afn is
        cleared, so a call from outside the module (a driver, a library callback) passes nothing.
        A byval parameter (cq-0jq1) points at the callee's own copy of the argument, made between the
        caller and the callee (LangRef, byval) at an address no object of the caller has: it is an
        object of `f`'s frame, registered here as an alloca of its type is, with that provenance (the
        C oracle does the same, OracleInstr.cpp's __cqo_sh_byval_in)."""
        out: List[str] = []
        ptrs = []
        for k, (ty, v) in enumerate(f.params):
            if ty == "..." or not v or split_type(ty)[0] != "ptr":
                continue
            bt = self.byval_type(ty)
            if bt is not None:
                sh = self.tmp()
                out.append(f"{sh} = call i32 @__cqd_rega(ptr {v}, i64 ptrtoint (ptr getelementptr ({bt}, "
                           f"ptr null, i32 1) to i64), i32 {self.alloca_site(f, v)})")
                self.param_ids[(f.name, v)] = sh
            elif k < self.NAID:
                ptrs.append((k, v))
        if not ptrs:
            return out
        fn, ok = self.tmp(), self.tmp()
        out += [f"{fn} = load ptr, ptr @__cqd_afn", f"{ok} = icmp eq ptr {fn}, {f.name}",
                "store ptr null, ptr @__cqd_afn"]
        for k, v in ptrs:
            g, l, sel = self.tmp(), self.tmp(), self.tmp()
            out += [f"{g} = getelementptr [{self.NAID} x i32], ptr @__cqd_aid, i64 0, i64 {k}",
                    f"{l} = load i32, ptr {g}", f"{sel} = select i1 {ok}, i32 {l}, i32 0"]
            self.param_ids[(f.name, v)] = sel
        return out

    def pass_ids(self, f: D.Function, ins: D.Inst) -> List[str]:
        """Before a direct call of a function of the module with pointer arguments: their allocation
        sites into @__cqd_aid, and the callee into @__cqd_afn (read by its `param_entry`)."""
        if ins.op != "call":
            return []
        callee = ins.callee
        if callee is None:
            # an indirect call (cq-kr9h): the called pointer goes to @__cqd_afn, and the entry of the
            # module function it is compares it with itself as for a direct call
            m = re.search(r"\bcall\b.*?(%(?:\"[^\"]*\"|[-A-Za-z$._0-9]+))\(", ins.text)
            if not m:
                return []
            callee = m.group(1)
        elif callee not in self.mod.functions:
            return []
        out = []
        for k, a in enumerate(D.split_operands(", ".join(ins.call_args))):
            ty, rest = split_type(a)
            v = rest.split()[-1] if rest.split() else ""
            if "(" in rest:     # a constant expression (`getelementptr inbounds (i8, ptr @A, i64 4)`), cq-985fi
                v = rest
            if ty != "ptr" or k >= self.NAID:
                continue
            sid = self.site_id(f, self.addr_root(f, v)[0]) if v.startswith("%") else self.sid(f, v)
            g = self.tmp()
            out += [f"{g} = getelementptr [{self.NAID} x i32], ptr @__cqd_aid, i64 0, i64 {k}",
                    f"store i32 {sid}, ptr {g}"]
        return out + [f"store ptr {callee}, ptr @__cqd_afn"] if out else []

    def tmp(self) -> str:
        self.n += 1
        return f"%__cqd{self.n}"

    # bits of one scalar value: (lines, lo, hi)
    def bits(self, ty: str, v: str) -> Tuple[List[str], str, str]:
        if v.startswith("@"):
            t = self.tmp()
            return [f"{t} = ptrtoint ptr {v} to i64"], t, "0"
        if not v.startswith("%"):
            c = const_bits(ty, v)
            if c is None:
                if ty == "ptr":
                    return [], "0", "0"
                D.unimplemented(f"probe of constant {ty} {v}")
            return [], str(c & ((1 << 64) - 1)), str(c >> 64)
        lines: List[str] = []
        if ty in _SCALAR_FP:
            w = _fp_storage(_SCALAR_FP[ty])
            t = self.tmp()
            lines.append(f"{t} = bitcast {ty} {v} to i{w}")
            ty, v = f"i{w}", t
        if ty == "ptr":
            t = self.tmp()
            return [f"{t} = ptrtoint ptr {v} to i64"], t, "0"
        w = int_width(ty)
        if not w:
            D.unimplemented(f"probe of type {ty}")
        if w < 64:
            t = self.tmp()
            lines.append(f"{t} = zext {ty} {v} to i64")
            return lines, t, "0"
        if w == 64:
            return lines, v, "0"
        if w > 128:
            D.unimplemented(f"probe of i{w}")
        lo, sh, hi = self.tmp(), self.tmp(), self.tmp()
        lines += [f"{lo} = trunc {ty} {v} to i64", f"{sh} = lshr {ty} {v}, 64", f"{hi} = trunc {ty} {sh} to i64"]
        return lines, lo, hi

    def probe(self, site: int, ops: List[Tuple[str, str]], res: Optional[Tuple[str, str]]) -> List[str]:
        """A __cqd_p call per vector lane (one for a scalar)."""
        allv = ops + ([res] if res else [])
        lanes = max((vec_of(t)[0] for t, _ in allv), default=0)
        out: List[str] = []
        for lane in range(max(lanes, 1)):
            args = []
            for t, v in ops + [("", "")] * (3 - len(ops)) + [res or ("", "")]:
                if not t:
                    args += ["i64 0", "i64 0"]
                    continue
                n, et = vec_of(t)
                if n:
                    if v.startswith("%"):
                        e = self.tmp()
                        out.append(f"{e} = extractelement {t} {v}, i32 {lane}")
                        v = e
                    else:
                        D.unimplemented(f"probe of vector constant {t} {v}")
                    t = et
                ls, lo, hi = self.bits(t, v)
                out += ls
                args += [f"i64 {lo}", f"i64 {hi}"]
            out.append(f"call void @__cqd_p(i32 {site}, {', '.join(args)})")
        return out

    def add_site(self, f: D.Function, ins: D.Inst, kind: str, op: str, ops: List[Tuple[str, str]], **kw) -> Site:
        s = Site(len(self.sites), f.name, ins.text, kind, op,
                 [vec_of(t)[1] for t, _ in ops], **kw)
        s.consts = {i: const_bits(vec_of(t)[1], v) for i, (t, v) in enumerate(ops)}
        self.sites.append(s)
        return s

    # ---- loops -------------------------------------------------------------------------------
    def find_loops(self, f: D.Function) -> List[Loop]:
        preds = f.preds()
        order = f.order
        entry = order[0]
        # reverse postorder
        seen, post = set(), []

        def dfs(b):
            stack = [(b, iter(f.blocks[b][-1].successors()))]
            seen.add(b)
            while stack:
                n, it = stack[-1]
                nxt = next(it, None)
                if nxt is None:
                    stack.pop()
                    post.append(n)
                elif nxt not in seen and nxt in f.blocks:
                    seen.add(nxt)
                    stack.append((nxt, iter(f.blocks[nxt][-1].successors())))
        dfs(entry)
        rpo = post[::-1]
        num = {b: i for i, b in enumerate(rpo)}
        idom = {entry: entry}

        def inter(a, b):
            while a != b:
                while num[a] > num[b]:
                    a = idom[a]
                while num[b] > num[a]:
                    b = idom[b]
            return a
        changed = True
        while changed:
            changed = False
            for b in rpo[1:]:
                ps = [p for p in preds.get(b, []) if p in idom]
                if not ps:
                    continue
                new = ps[0]
                for p in ps[1:]:
                    new = inter(p, new)
                if idom.get(b) != new:
                    idom[b] = new
                    changed = True

        def dominates(a, b):
            while True:
                if a == b:
                    return True
                if b == entry:
                    return False
                b = idom[b]
        loops: Dict[str, Set[str]] = {}
        for b in rpo:
            for s in f.blocks[b][-1].successors():
                if s in num and num[s] <= num[b]:
                    if not dominates(s, b):
                        raise IrreducibleCycle(f"cq: unimplemented: chk-drivers: irreducible cycle in {f.name} ({b} -> {s})")
                    body = loops.setdefault(s, {s})
                    work = [b]
                    while work:
                        x = work.pop()
                        if x not in body:
                            body.add(x)
                            work += [p for p in preds.get(x, []) if p in num]
        out = []
        for h in sorted(loops, key=lambda h: num[h]):
            out.append(Loop(0, f.name, h, None, loops[h]))
        for lp in out:
            cands = [o for o in out if o is not lp and lp.header in o.blocks and lp.blocks <= o.blocks]
            if cands:
                par = min(cands, key=lambda o: len(o.blocks))
                lp.parent = out.index(par)
        return out

    # ---- the rewrite -------------------------------------------------------------------------
    def rewrite(self) -> str:
        mod = self.mod
        out_lines: List[str] = []
        fn_text: Dict[str, List[str]] = {}
        for f in mod.functions.values():
            fn_text[f.name] = self.rewrite_function(f)
        i = 0
        lines = mod.lines
        self.ctors: List[str] = []
        while i < len(lines):
            line = lines[i]
            s = D.strip_comment(line)
            if s.startswith("@llvm.global_ctors ="):
                # the module's static constructors run from __cqd_globals, after the runtime is set up and the
                # globals registered (Darwin runs them before the runtime's own constructor), in priority order
                self.ctors = D.take_ctors(s + "\n")[1]
                i += 1
                continue
            if s.startswith("define "):
                m = re.search(r"(@(?:\"[^\"]*\"|[-A-Za-z$._0-9]+))\(", s)
                out_lines.append(line)
                out_lines += fn_text[m.group(1)]
                while not lines[i].startswith("}"):
                    i += 1
                out_lines.append("}")
                i += 1
                continue
            out_lines.append(line)
            i += 1
        out_lines += self.decls()
        return "\n".join(out_lines) + "\n"

    def decls(self) -> List[str]:
        d = ["declare void @__cqd_p(i32, i64, i64, i64, i64, i64, i64, i64, i64)",
             "declare void @__cqd_m(i32, ptr, ptr, i64, i32)", "declare void @__cqd_mi(ptr, ptr, i64, i32)",
             "declare i64 @__cqd_ms(ptr, ptr, i32)", "declare i32 @__cqd_regs(ptr, i64)",
             "declare i32 @__cqd_rega(ptr, i64, i32)", "declare void @__cqd_regg(ptr, i64, i32)",
             "declare void @__cqd_pst(ptr, ptr, i32)", "declare void @__cqd_vastart(ptr)", "declare void @__cqd_ub()", "declare void @__cqd_end(i32, i32)", "declare void @__cqd_vacall(i64, i64, i64)", "declare void @__cqd_vacopy(ptr, ptr)", "declare i32 @__cqd_pld(ptr, ptr)",
             "@__cqd_afn = internal global ptr null", "@__cqd_rid = internal global i32 0",
             f"@__cqd_aid = internal global [{self.NAID} x i32] zeroinitializer",
             "declare void @__cqd_hdr(i32, i1)", "declare void @__cqd_ctx(i32)", "declare void @__cqd_fn()"]
        d.append("define void @__cqd_globals() {")
        for g, ty in self.registered_globals():
            d.append(f"  call void @__cqd_regg(ptr {g}, i64 ptrtoint (ptr getelementptr ({ty}, ptr null, i32 1) to i64), "
                     f"i32 {self.gid(g)})")
        d += [f"  call void {f}()" for f in self.ctors] + ["  ret void", "}"]
        return d

    def rewrite_function(self, f: D.Function) -> List[str]:
        loops = self.find_loops(f)
        base = len(self.loops)
        for k, lp in enumerate(loops):
            lp.id = base + k
            if lp.parent is not None:
                lp.parent += base
        self.loops += loops
        by_header = {lp.header: lp for lp in loops}
        children: Dict[Optional[int], List[Loop]] = {}
        for lp in loops:
            children.setdefault(lp.parent, []).append(lp)
        preds = f.preds()
        for b in f.order:
            for ins in f.blocks[b]:
                if self.shadowed(ins):
                    self.shadow[(f.name, ins.dest)] = self.tmp()
        body: List[str] = []
        for bi, b in enumerate(f.order):
            if bi > 0:
                body.append(f"{b[1:]}:")
            insts = f.blocks[b]
            pre: List[str] = []
            if bi == 0:
                pre += ["call void @__cqd_fn()"] + self.param_entry(f)
                pre += [f"call void @__cqd_ctx(i32 {lp.id})" for lp in children.get(None, [])]
            phis = [x for x in insts if x.op == "phi"]
            rest = [x for x in insts if x.op != "phi"]
            if b in by_header:
                lp = by_header[b]
                be = self.tmp()
                inc = ", ".join(f"[ {'true' if p in lp.blocks else 'false'}, {p} ]" for p in preds[b])
                body.append(f"  {be} = phi i1 {inc}")
            body += ["  " + x.text for x in phis]
            body += ["  " + x for x in (self.shadow_phi(f, ph) for ph in phis) if x]
            if b in by_header:
                lp = by_header[b]
                body.append(f"  call void @__cqd_hdr(i32 {lp.id}, i1 {be})")
                pre += [f"call void @__cqd_ctx(i32 {c.id})" for c in children.get(lp.id, [])]
            body += ["  " + x for x in pre]
            prev = None
            for ins in rest:
                before, after = self.instrument(f, ins)
                pb, pa = self.provenance(f, ins, prev)
                body += ["  " + x for x in before + self.pass_ids(f, ins) + pb]
                body.append("  " + ins.text)
                body += ["  " + x for x in after + pa]
                prev = ins
        return body

    @staticmethod
    def va_call_info(ins: D.Inst) -> Optional[Tuple[int, int, int]]:
        """(gp registers, sse registers, overflow bytes) the arguments of a call of a variadic function take: the
        SysV classification over the IR argument types, as the oracle's variadicStackBytes (a byval argument
        counts 4096 bytes: its size is not read here)."""
        m = re.search(r"\bcall\b[^@%]*?\(([^()]*\.\.\.)\)\s*[@%]", ins.text)
        if not m:
            return None
        named = len([x for x in D.split_operands(m.group(1)[:-3]) if x.strip()])
        gp = sse = off = 0
        for i, (ty, _v) in enumerate(_operand_pairs(", ".join(ins.call_args))):
            stack, sz, al = False, 0, 8
            if "byval" in ty:
                stack, sz = True, 4096
            elif ty == "ptr" or (re.fullmatch(r"i\d+", ty) and int(ty[1:]) <= 64):
                if gp < 6:
                    gp += 1
                else:
                    stack, sz = True, 8
            elif ty == "i128":
                if gp < 5:
                    gp += 2
                else:
                    stack, sz, al = True, 16, 16
            elif ty in ("float", "double", "half", "bfloat"):
                if sse < 8:
                    sse += 1
                else:
                    stack, sz = True, 8
            else:                                    # x86_fp80 and anything else: memory class
                stack, sz, al = True, 16, 16
            if stack and i >= named:
                off = (off + al - 1) // al * al + (sz + 7) // 8 * 8
        return gp, sse, (off + 8 if off else 0)

    def instrument(self, f: D.Function, ins: D.Inst) -> Tuple[List[str], List[str]]:
        if ins.op == "unreachable":
            return ["call void @__cqd_ub()"], []
        before, after = self.instrument1(f, ins)
        if ins.op == "call" and ins.callee in _ENDS:
            # cq-yd85w: the program ends here, in the domain (Obs.ended)
            code = "i32 0"
            if _ENDS[ins.callee] == 0 and ins.call_args:
                code = ins.call_args[0].split()[0] + " " + ins.call_args[0].split()[-1]
            before = before + [f"call void @__cqd_end(i32 {1 if _ENDS[ins.callee] else 0}, {code})"]
        if ins.op == "call" and ins.callee != "@llvm.va_start.p0":
            info = self.va_call_info(ins)
            if info:
                before = [f"call void @__cqd_vacall(i64 {info[0]}, i64 {info[1]}, i64 {info[2]})"] + before
        return before, after

    def instrument1(self, f: D.Function, ins: D.Inst) -> Tuple[List[str], List[str]]:
        op = ins.op
        rhs = ins.text.split("=", 1)[1].strip() if ins.dest else ins.text
        if op in ("udiv", "sdiv", "urem", "srem", "shl", "lshr", "ashr", "fadd", "fsub", "fmul", "fdiv", "frem"):
            words = rhs.split()
            j = 1
            while words[j] in _FLAGS:
                j += 1
            tail = " ".join(words[j:])
            ty, rest = split_type(tail)
            a, b = [x.strip() for x in D.split_operands(rest)]
            ops = [(ty, a), (ty, b)]
            et = vec_of(ty)[1]
            if op in ("udiv", "sdiv", "urem", "srem"):
                s = self.add_site(f, ins, "div", op, ops, width=int_width(et))
                return self.probe(s.id, ops, None), []
            if op in ("shl", "lshr", "ashr"):
                s = self.add_site(f, ins, "shift", op, ops, width=int_width(et))
                return self.probe(s.id, ops, None), []
            s = self.add_site(f, ins, "frem" if op == "frem" else "fpres", op, ops)
            return [], self.probe(s.id, ops, (ty, ins.dest))
        if op in ("fptosi", "fptoui"):
            m = re.match(r"\w+\s+(.*)\s+to\s+(\S+)$", rhs)
            ty, rest = split_type(m.group(1))
            to = vec_of(m.group(2))[1]
            ops = [(ty, rest.strip())]
            s = self.add_site(f, ins, "fptoi", op, ops, to_bits=int_width(to), to_signed=(op == "fptosi"))
            return self.probe(s.id, ops, None), []
        if op == "call" and ins.callee:
            c = ins.callee
            pairs = _operand_pairs(", ".join(ins.call_args))
            ret_ty = None
            if ins.dest:
                m = re.search(r"call\s+(?:\w+\s+)*?(\S+|<[^>]*>)\s+@", ins.text)
                rm = re.search(r"\bcall\b(.*?)@", ins.text)
                rt = rm.group(1).split() if rm else []
                rt = [w for w in rt if w not in _FLAGS and w not in ("noundef", "zeroext", "signext", "fastcc",
                                                                       "nnan", "ninf", "nsz", "arcp")]
                ret_ty = " ".join(rt) if rt else None
            # the overload suffixes, each after its own dot (@llvm.memset.p0.i64, @llvm.fshl.v4i32;
            # before cq-ir5z one dot only, so no memory intrinsic was range-checked)
            base = re.sub(r"(?:\.(?:[a-z]\d+|v\d+[a-z]\d+|p0))+$", "", c)
            if base in ("@llvm.memcpy", "@llvm.memmove", "@llvm.memset", "@llvm.memcpy.inline",
                        "@llvm.memset.inline"):
                return self.intrinsic_range(f, pairs, src=not base.startswith("@llvm.memset")), []
            if base in ("@llvm.fshl", "@llvm.fshr"):
                s = self.add_site(f, ins, "fsh", c, pairs, width=int_width(vec_of(pairs[0][0])[1]))
                return self.probe(s.id, pairs, None), []
            if base in ("@llvm.ctlz", "@llvm.cttz"):
                s = self.add_site(f, ins, "ctz", c, pairs[:1], width=int_width(vec_of(pairs[0][0])[1]))
                return self.probe(s.id, pairs[:1], None), []
            if base == "@llvm.abs":
                s = self.add_site(f, ins, "abs", c, pairs[:1], width=int_width(vec_of(pairs[0][0])[1]))
                return self.probe(s.id, pairs[:1], None), []
            if base in ("@llvm.maxnum", "@llvm.minnum"):
                s = self.add_site(f, ins, "minmax", c, pairs)
                return self.probe(s.id, pairs, None), []
            if base in ("@llvm.fma", "@llvm.fmuladd", "@llvm.sqrt"):
                s = self.add_site(f, ins, "fpres", c, pairs)
                return [], self.probe(s.id, pairs, (ret_ty, ins.dest))
            cm = re.match(r"@llvm\.experimental\.constrained\.(\w+)\.", c)
            if cm:
                kind = cm.group(1)
                data = [p for p in pairs if p[0] != "metadata"]
                if kind in ("fadd", "fsub", "fmul", "fdiv", "fma", "sqrt", "fmuladd"):
                    s = self.add_site(f, ins, "fpres", c, data)
                    return [], self.probe(s.id, data, (ret_ty, ins.dest))
                if kind == "frem":
                    s = self.add_site(f, ins, "frem", c, data)
                    return [], self.probe(s.id, data, (ret_ty, ins.dest))
                if kind in ("fptosi", "fptoui"):
                    tob = int(re.match(r"@llvm\.experimental\.constrained\.\w+\.i(\d+)", c).group(1))
                    s = self.add_site(f, ins, "fptoi", c, data[:1], to_bits=tob, to_signed=(kind == "fptosi"))
                    return self.probe(s.id, data[:1], None), []
                return [], []
            if c.startswith("@cq_theta_"):
                s = self.add_site(f, ins, "angle", c, pairs[1:2])
                return self.probe(s.id, pairs[1:2], None), []
            if c == "@cq_phi":
                s = self.add_site(f, ins, "angle", c, pairs[0:1])
                return self.probe(s.id, pairs[0:1], None), []
            if c.startswith("@llvm.va_start"):
                return [], [f"call void @__cqd_vastart(ptr {pairs[0][1]})"]
            if c.startswith("@llvm.va_copy"):
                return [], [f"call void @__cqd_vacopy(ptr {pairs[0][1]}, ptr {pairs[1][1]})"]
            if c in _LIB_N:
                # the C library's memory functions (cq-z8gj): their n bytes, as the intrinsics'
                d, rest = _LIB_N[c]
                return self.intrinsic_range(f, [pairs[d], pairs[rest[0]] if rest else pairs[d], pairs[_LIB_N_LEN[c]]],
                                            src=bool(rest)), []
            if c in _LIB_STR:
                return self.string_ranges(f, c, pairs), []
            if c in _ALLOC_CALLS and ins.dest:
                vals = [v for _, v in pairs]
                sh = self.shadow.get((f.name, ins.dest)) or self.tmp()
                if c == "@malloc":
                    return [], [f"{sh} = call i32 @__cqd_regs(ptr {ins.dest}, i64 {vals[0]})"]
                if c in ("@aligned_alloc", "@realloc"):
                    return [], [f"{sh} = call i32 @__cqd_regs(ptr {ins.dest}, i64 {vals[1]})"]
                t = self.tmp()
                return [], [f"{t} = mul i64 {vals[0]}, {vals[1]}", f"{sh} = call i32 @__cqd_regs(ptr {ins.dest}, i64 {t})"]
            return [], []
        if op == "alloca":
            m = re.match(r"alloca\s+(?:inalloca\s+)?(.*)$", rhs)
            ty, rest = split_type(m.group(1))
            cnt = None
            parts = D.split_operands(rest.lstrip(","))
            if parts and not parts[0].startswith("align") and not parts[0].startswith("addrspace"):
                cty, cv = split_type(parts[0])
                cnt = (cty, cv.split()[-1])
            size = f"ptrtoint (ptr getelementptr ({ty}, ptr null, i32 1) to i64)"
            after = []
            if cnt:
                cty, cv = cnt
                if cty != "i64":
                    t = self.tmp()
                    after.append(f"{t} = zext {cty} {cv} to i64")
                    cv = t
                t2 = self.tmp()
                after.append(f"{t2} = mul i64 {size}, {cv}")
                size = t2
            sh = self.shadow.get((f.name, ins.dest)) or self.tmp()
            after.append(f"{sh} = call i32 @__cqd_rega(ptr {ins.dest}, i64 {size}, i32 {self.alloca_site(f, ins.dest)})")
            return [], after
        if op in ("load", "store"):
            ptr_txt = ins.operands[1]
            pv = ptr_txt.split()[-1]
            if not pv.startswith("%"):
                return [], []
            root, variable = self.addr_root(f, pv)
            classical = self.taint.classical(f, pv)
            if not variable and not self.sized_at_run_time(f, root):
                if root == pv:
                    return [], []          # the object itself, at offset 0
                # a constant offset into a global or a fixed-size alloca (cq-z8gj): range-checked,
                # not a mem site (its §2 rows are static)
                ty = split_type(re.sub(r"^(?:(?:volatile|atomic)\s+)+", "", ins.operands[0]))[0]
                nb = f"ptrtoint (ptr getelementptr ({ty}, ptr null, i32 1) to i64)"
                return [f"call void @__cqd_mi(ptr {root}, ptr {pv}, i64 {nb}, i32 {self.site_id(f, root)})"], []
            # load/store volatile|atomic: the type follows the keywords
            ty = split_type(re.sub(r"^(?:(?:volatile|atomic)\s+)+", "", ins.operands[0]))[0]
            s = self.add_site(f, ins, "mem", op, [], classical=classical)
            nb = f"ptrtoint (ptr getelementptr ({ty}, ptr null, i32 1) to i64)"
            return [f"call void @__cqd_m(i32 {s.id}, ptr {root}, ptr {pv}, i64 {nb}, i32 {self.site_id(f, root)})"], []
        return [], []

    def intrinsic_range(self, f: D.Function, pairs: List[Tuple[str, str]], src: bool) -> List[str]:
        """A memory intrinsic's destination range, and with `src` its source range, for the runner
        (`__cqd_mi`), before the intrinsic runs: one outside its object ends the sample there as
        "oob" (cq-ir5z); one the runner cannot place ends the in-process worker after the sample."""
        (lty, ln) = pairs[2]
        if not int_width(lty) or not (ln.startswith("%") or const_bits(lty, ln) is not None):
            return ["call void @__cqd_mi(ptr null, ptr null, i64 1, i32 0)"]
        out = []
        if int_width(lty) != 64:
            t = self.tmp()
            out.append(f"{t} = zext {lty} {ln} to i64")
            ln = t
        for pty, pv in pairs[:2] if src else pairs[:1]:
            if pty != "ptr" or not (pv.startswith("%") or pv.startswith("@")):
                out.append("call void @__cqd_mi(ptr null, ptr null, i64 1, i32 0)")
                continue
            root = self.addr_root(f, pv)[0] if pv.startswith("%") else pv
            out.append(f"call void @__cqd_mi(ptr {root}, ptr {pv}, i64 {ln}, i32 {self.site_id(f, root)})")
        return out

    def _root(self, f: D.Function, pty: str, pv: str) -> Optional[str]:
        if pty != "ptr" or not (pv.startswith("%") or pv.startswith("@")):
            return None
        return self.addr_root(f, pv)[0] if pv.startswith("%") else pv

    def string_ranges(self, f: D.Function, c: str, pairs: List[Tuple[str, str]]) -> List[str]:
        """strlen(s), strcpy/stpcpy(d, s), strcat(d, s) (cq-z8gj): each string has a NUL inside its
        object (`__cqd_ms`), and a copy's destination range lies inside the destination's object
        (`__cqd_mi`), checked before the call. A string the runner cannot place ends the in-process
        worker after the sample."""
        out: List[str] = []
        lens: List[Optional[str]] = [None, None]
        # the strings read: strlen's, the source, and strcat's destination too
        for k in (0,) if c == "@strlen" else (0, 1) if c == "@strcat" else (1,):
            pty, pv = pairs[k]
            root = self._root(f, pty, pv)
            if root is None:
                out.append("call void @__cqd_mi(ptr null, ptr null, i64 1, i32 0)")
                continue
            t = self.tmp()
            out.append(f"{t} = call i64 @__cqd_ms(ptr {root}, ptr {pv}, i32 {self.site_id(f, root)})")
            lens[k] = t
        if c == "@strlen":
            return out
        (dty, dv), sl = pairs[0], lens[1]
        droot = self._root(f, dty, dv)
        if droot is None or sl is None or (c == "@strcat" and lens[0] is None):
            return out
        n = self.tmp()
        out.append(f"{n} = add i64 {sl}, 1")
        dst = dv
        if c == "@strcat":
            dst = self.tmp()
            out.append(f"{dst} = getelementptr i8, ptr {dv}, i64 {lens[0]}")
        out.append(f"call void @__cqd_mi(ptr {droot}, ptr {dst}, i64 {n}, i32 {self.site_id(f, droot)})")
        return out

    @staticmethod
    def sized_at_run_time(f: D.Function, root: str) -> bool:
        """The object under `root` may have a size fixed only at run time (cq-faa5): a VLA alloca, or
        any root that is not a constant-count alloca or a global (a parameter, a heap block, a loaded
        pointer). A constant offset into it can still leave it (q[0] of a zero-length VLA)."""
        if not root.startswith("%"):
            return False
        d = f.defs.get(root)
        if d is None or d.op != "alloca":
            return True
        m = re.match(r".*?=\s*alloca\s+(?:inalloca\s+)?(.*)$", D.strip_comment(d.text))
        if not m:
            return True
        parts = D.split_operands(split_type(m.group(1))[1].lstrip(","))
        return bool(parts) and not parts[0].startswith(("align", "addrspace")) and "%" in parts[0]

    @staticmethod
    def _int_provenance(f: D.Function, x: str) -> Optional[str]:
        """The pointer an address-sized integer derives from: through add/sub/or/and/xor with
        constants or integers, to a ptrtoint's operand (None when there is none)."""
        seen: Set[str] = set()
        work = [x]
        while work:
            y = work.pop()
            if y in seen or not y.startswith("%"):
                continue
            seen.add(y)
            d = f.defs.get(y)
            if d is None:
                continue
            if d.op == "ptrtoint":
                src = d.refs()
                return src[0] if src else None
            if d.op in ("add", "sub", "or", "and", "xor"):
                work += d.refs()[::-1]
        return None

    def addr_root(self, f: D.Function, v: str) -> Tuple[str, bool]:
        """Walk GEPs back to the base value; variable = some GEP index is not a constant, or the
        base is a phi/select (pointer induction, a pointer chosen at run time)."""
        variable = False
        for _ in range(64):
            d = f.defs.get(v)
            if d is not None and d.op == "inttoptr":
                # integer arithmetic on an address (107's u.v += 4): the provenance is the pointer
                # under the ptrtoint, the offset counts as variable (cq-nqna)
                src = d.refs()
                p = self._int_provenance(f, src[0]) if src else None
                if p is None:
                    return v, True
                v, variable = p, True
                continue
            if d is None or d.op != "getelementptr":
                if d is not None and d.op in ("phi", "select"):
                    variable = True
                return v, variable
            parts = d.operands
            for idx in parts[2:]:
                if "%" in idx:
                    variable = True
            base = parts[1].split()[-1]
            if "getelementptr" in parts[1]:
                # a constant-expression GEP as the base (`ptr getelementptr inbounds (i8, ptr @g,
                # i64 112)`, musl's __exp_data tables): a constant offset from the global it names
                m = re.search(r"\(.*?\bptr\s+([@%][-\w.$]+)", parts[1])
                if m:
                    base = m.group(1)
            if not base.startswith("%"):
                return base, variable
            v = base
        return v, variable


def _driver_main(spec: DriverSpec) -> str:
    """The probe driver: setup once, then `cqd_serve` (RUNTIME_C) runs every sample through
    `cqd_call`, which loads one record's argument bits and makes that call."""
    out = [D.DRIVER_PRELUDE, "#include <stdio.h>\n#include <stdlib.h>\n#include <unistd.h>",
           "void __cqd_reg(void *, unsigned long long); void __cqd_globals(void);",
           "void cqd_serve(void (*)(int, char **)); void cqd_load(void *, unsigned long, const char *);"]
    out += spec.protos
    npt = sum(1 for c in spec.calls for a in c["args"] if D.parse_ctype(a["ctype"]).kind == "p")
    out.append(f"static void *cqd_ptr[{max(npt, 1)}];   /* the pointer expressions, evaluated after setup */")
    # a fill (drivers.py): the token "c:<hex>,<hex>,..." writes the object's elements
    out.append("static void cqd_fill(void *p, int st, int nb, int n, const char *s) {\n"
               "    for (int k = 0; k < n && *s; k++) { char *e; unsigned long long x = strtoull(s, &e, 16);\n"
               "        memcpy((char *)p + (size_t)k * st, &x, nb); s = *e == ',' ? e + 1 : e; }\n}")
    out.append("static void cqd_call(int call, char **tok) {")
    kp = 0
    out.append("    switch (call) {")
    for ci, call in enumerate(spec.calls):
        lines = [f"    case {ci}: {{"]
        for j, a in enumerate(call["args"]):
            ct = D.parse_ctype(a["ctype"])
            if ct.kind == "p":
                if a.get("fill"):
                    if a["fill"]["w"] > 64:
                        D.unimplemented(f"{spec.example}: a fill of {a['fill']['ctype']} in the probe build")
                    lines.append(f"        if (tok[{j}][0] == 'c') cqd_fill(cqd_ptr[{kp}], {D._fill_stride(a['fill'])}, "
                                 f"{a['fill']['w'] // 8 or 1}, {a['fill']['n']}, tok[{j}] + 2);")
                kp += 1
                continue
            n = 1 if ct.bits == 1 else (10 if ct.bits == 80 else ct.bits // 8)
            lines.append(f"        {ct.spelling} cqd_a{j}; memset(&cqd_a{j}, 0, sizeof cqd_a{j}); "
                         f"cqd_load(&cqd_a{j}, {n}, tok[{j}]);")
            if ct.bits == 1:
                lines.append(f"        cqd_a{j} = (*(unsigned char *)&cqd_a{j}) & 1;")
        lines.append(f"        CQD_CALL_{ci};")
        lines.append("        break; }")
        out += lines
    out.append("    }")
    out.append("}")
    out.append("int main(void) {")
    out.append("    " + spec.setup)
    out.append("    __cqd_globals();")
    out.append("    cqd_serve(cqd_call);")
    out.append("    return 0;\n}")
    return "\n".join(out) + "\n"


_JOIN_CALL = re.compile(r'call i32 @(?:pthread_join|"\\01_pthread_join")\((.*)\)')


def _thread_names(ll: str) -> str:
    """The thread calls of a probe module as RUNTIME_C's collapse (CR rule 24; cqo_rt.c, OracleInstr.cpp
    replaceLibrary): the _r forms when some pthread_join of the module has a second operand other than the null
    constant. Darwin's asm-label spelling @"\\01_pthread_join" is the same function (cq-cj4r)."""
    asks = any(not m.group(1).rstrip().endswith(" null") for m in _JOIN_CALL.finditer(ll))
    r = "_r" if asks else ""
    ll = re.sub(r'@(?:pthread_create|"\\01_pthread_create")(?=[\s(])', "@__cqd_pthread_create" + r, ll)
    ll = re.sub(r'@(?:pthread_join|"\\01_pthread_join")(?=[\s(])', "@__cqd_pthread_join" + r, ll)
    return re.sub(r'@(?:pthread_detach|"\\01_pthread_detach")(?=[\s(])', "@__cqd_pthread_detach", ll)


# Process state a sample can change that the in-process runner does not restore: such a module runs
# every sample in a worker of its own (cqd_isolate), as a child forked per sample would.
_ISOLATE_CALLS = {"@signal", "@sigaction", "@sigprocmask", "@pthread_sigmask", "@pthread_create",
                  "@atexit", "@alarm", "@setitimer", "@fork", "@vfork", "@sigaltstack"}
# Heap allocation: a module that allocates or frees runs every sample in a worker of its own, forked
# from the post-setup state, so each sample's heap (its addresses and the bytes an uninitialized
# block holds) is the one the setup left (cq-z8gj).
_HEAP_CALLS = {"@malloc", "@calloc", "@realloc", "@reallocf", "@aligned_alloc", "@posix_memalign", "@valloc",
               "@free", "@strdup", "@strndup"}
# A sample runs at most this many loop-header executions; past it, it ends as a timeout would.
HDR_CAP = int(os.environ.get("CQD_HDR_CAP", str(1 << 20)))   # the probe runtime's default (RUNTIME_C)


def hdr_cap() -> int:
    """The probe's step budget per sample: $CQD_HDR_CAP, else the cost budget (cq-g8md)."""
    return int(os.environ["CQD_HDR_CAP"]) if os.environ.get("CQD_HDR_CAP") else cost_budget()
RSS_CAP = 512 << 20          # bytes: a worker whose peak resident size passes it is replaced


_CC = ["-w", "-O0", "-target", "x86_64-apple-macosx"]
_PROBE_VERSION = "probe-exe-1"


def _rt_object() -> Path:
    """The object of the probe runtime (RUNTIME_C with its process-wide #defines), compiled once per
    content and kept in the tool cache (run.tool_root): the same object serves every example (cq-wx6s), whose own
    counts come from its driver."""
    defs = {"HANG_CPU_S": HANG_CPU_S, "CQD_HDR_CAP": f"{HDR_CAP}LL", "CQD_RSS_CAP": f"{RSS_CAP}LL"}
    text = ("".join(f"#define {k} {v}\n" for k, v in defs.items()) + RUNTIME_C).encode()
    h = hashlib.sha256(text + str(LLVM_BIN).encode()).hexdigest()[:20]
    from cqcheck import run as _run
    obj = _run.tool_root() / "probe-rt" / f"{h}.o"
    if obj.exists():
        return obj
    with _run.key_lock(obj):
        _build_rt_object(obj, text)
    return obj


def _build_rt_object(obj: Path, text: bytes) -> None:
    if not obj.exists():
        obj.parent.mkdir(parents=True, exist_ok=True)
        tmp = obj.with_suffix(f".{os.getpid()}.{threading.get_ident()}.tmp.o")
        src = tmp.with_suffix(".c")
        src.write_bytes(text)
        r = subprocess.run([str(LLVM_BIN / "clang"), *_CC, "-c", str(src), "-include", "stdbool.h", "-o", str(tmp)],
                           capture_output=True, text=True)
        src.unlink()
        if r.returncode != 0:
            D.unimplemented(f"probe runtime build failed:\n{r.stderr[-3000:]}")
        os.replace(tmp, obj)


_LD: List[List[str]] = []


def _ld_command(objs: Sequence[str], out: str) -> List[str]:
    """The link job clang runs for `clang -target x86_64-apple-macosx <objs> -lm -o <out>` (taken from
    `clang -###` once per clang binary, kept in the tool cache), run without the clang driver's start (~0.3 s per call)."""
    if not _LD:
        from cqcheck import run as _run
        clang = LLVM_BIN / "clang"
        st = clang.stat()
        import platform   # the job names the SDK and the OS version it links for
        h = hashlib.sha256(f"{clang.resolve()}\0{st.st_size}\0{st.st_mtime_ns}\0{platform.platform()}\0"
                           f"{platform.mac_ver()[0]}".encode()).hexdigest()[:20]
        kept = _run.tool_root() / "probe-ld" / f"{h}.json"
        try:
            _LD.append(json.loads(kept.read_text()))
        except (OSError, ValueError):
            pass
    if not _LD:
        with tempfile.TemporaryDirectory(prefix="cqd-ld-") as d:
            o = Path(d) / "cqd_in.o"
            o.write_bytes(b"")
            r = subprocess.run([str(LLVM_BIN / "clang"), "-###", "-target", "x86_64-apple-macosx", str(o), "-lm", "-lc++",
                                "-o", "cqd_out"], capture_output=True, text=True)
            jobs = [ln for ln in r.stderr.splitlines() if ln.startswith(" \"")]
            cmd = shlex.split(jobs[-1]) if jobs else []
            if r.returncode != 0 or str(o) not in cmd or "cqd_out" not in cmd:
                D.unimplemented(f"probe link: cannot read the link job of clang -###:\n{r.stderr[-3000:]}")
            _LD.append(cmd)
            kept.parent.mkdir(parents=True, exist_ok=True)
            tmp = kept.with_name(f"{kept.name}.{os.getpid()}.{threading.get_ident()}.tmp")
            tmp.write_text(json.dumps(cmd))
            os.replace(tmp, kept)
    cmd = []
    for x in _LD[0]:
        if x.endswith("cqd_in.o"):
            cmd += list(objs)
        elif x == "cqd_out":
            cmd.append(out)
        else:
            cmd.append(x)
    return cmd


class ProbeBuild:
    """The probe build of one example and its server process: `run` sends a batch of samples and
    reads one observation per sample (RUNTIME_C)."""

    def __init__(self, spec: DriverSpec, example_dir: Path, work: Path):
        self.spec = spec
        self.example_dir = Path(example_dir)
        self.work = work
        o1 = sorted(self.example_dir.glob("*.O1.ll"))
        if len(o1) != 1:
            D.unimplemented(f"{spec.example}: expected one .O1.ll")
        self.mod = D.read_module(o1[0])
        self.ins = Instrumenter(self.mod, spec)
        self.exe = work / "probe"
        self.proc: Optional[subprocess.Popen] = None
        self.build()

    def isolate(self) -> bool:
        if any(n in self.mod.declares or n in self.mod.functions for n in _ISOLATE_CALLS | _HEAP_CALLS):
            return True
        return any("thread_local" in line for line in self.mod.globals.values())

    def build(self):
        w = self.work
        w.mkdir(parents=True, exist_ok=True)
        ll = self.ins.rewrite()
        stubs = []
        markers = ("@cq_phi", "@__cq_invert_begin", "@__cq_invert_end", "@__cq_tape_begin", "@__cq_tape_end")
        for name in markers:
            if name in self.mod.declares:
                stubs.append(_stub_for(self.mod.declares[name], identity=False))
        for name, line in self.mod.declares.items():
            if name.startswith("@cq_theta_") or name.startswith("@cq_measure_"):
                stubs.append(_stub_for(line, identity=True))
        # the stubs join the probe module in place of their declarations: one compile, not two
        stubbed = {self.mod.declares[n] for n in markers if n in self.mod.declares}
        stubbed |= {line for n, line in self.mod.declares.items()
                    if n.startswith("@cq_theta_") or n.startswith("@cq_measure_")}
        ll = "\n".join(ln for ln in ll.split("\n") if ln not in stubbed)
        # threads: single-thread collapse (CR rule 24), as the C oracle runs them (cqo_rt.c): the
        # start routine runs to completion inside pthread_create, so every probe observation is a
        # function of the input (cq-nfv3: 106's real threads raced on the probe's buffer and counters)
        ll = _thread_names(ll)
        # rulings Q8: no direct host call runs for real here either (a real fgets would read the server's
        # own batch pipe: 210); the same stand-ins as the C oracle, so the same inputs reach the same paths
        # cq-8bq66 (CR rule 16): a stream call by name is the host's whatever the module defines, as in the C oracle
        from cqcheck import oracle as _oracle
        ll = _oracle.host_streams(ll + "\n" + "\n".join(stubs) + "\n")
        # cq-tgl3i: the scanf family, the host's on the checker's empty input (fx_call.h cqd_in_*), never this pipe
        ll = D.route_scans(ll)
        callees = D.effect_callees(ll, D.proto_definitions(self.spec) | D.corpus_roots())
        self.fx = bool(callees) or f"@{D.SCAN_PREFIX}" in ll
        ll = D.rename_effects(ll, callees) + D.effect_wrappers_ir(callees)
        (w / "probe.ll").write_text(ll)
        (w / "driver.c").write_text(_driver_main(self.spec)
                                    + f"const int cqd_nsites = {max(1, len(self.ins.sites))}, "
                                      f"cqd_nloops = {max(1, len(self.ins.loops))}, "
                                      f"cqd_isolate = {int(self.isolate())};\n")
        self._splice_calls()
        self._link_cached()

    def _link_cached(self):
        """_link, once per content (cq-8m6v): the executable is kept in the sample cache by a hash of
        the probe module, the driver, the runtime object and the toolchain, so a second probe build
        of the same example (drop_subst_out_of_domain, report's prebuild) starts no tool. A fresh
        executable is launched once with no batch before it is published, so the host's first-run
        scan of a new binary is paid there, not inside a batch."""
        w = self.work
        h = hashlib.sha256()
        # the stand-ins the fx object compiles (fx_call.h, fx_standin.h, and this file's fx_probe.c text) are part of the
        # executable: without them a changed input model kept serving a stale probe (ruling Q5)
        fx = [(D.REPO / "checker" / "oracle" / "fx_call.h").read_text(),
              (D.REPO / "checker" / "rt" / "fx_standin.h").read_text(),
              (D.REPO / "checker" / "rt" / "cq_standin.h").read_text(), Path(__file__).read_text()] if self.fx else []
        for part in (_PROBE_VERSION, str(LLVM_BIN), " ".join(_CC), str(_rt_object()), (w / "probe.ll").read_text(),
                     (w / "driver.c").read_text(), *fx):
            h.update(part.encode() + b"\0")
        final = _cache_dir() / "probe" / h.hexdigest()[:24]
        if final.exists():
            from cqcheck import cachegc
            cachegc.used(final)
        else:
            from cqcheck import run as _run
            with _run.key_lock(final):
                if not final.exists():
                    self._link()
                    try:
                        subprocess.run([str(self.exe)], stdin=subprocess.DEVNULL, capture_output=True,
                                       cwd=str(w), timeout=300, start_new_session=True)
                    except subprocess.TimeoutExpired:
                        pass
                    final.parent.mkdir(parents=True, exist_ok=True)
                    tmp = final.with_name(f"{final.name}.{os.getpid()}.{threading.get_ident()}.tmp")
                    shutil.copy2(self.exe, tmp)
                    os.replace(tmp, final)
        self.exe = final

    def _splice_calls(self):
        """The call statements: the drivers.txt pointer expressions (the same in every sample of a
        call) and the scalar argument variables; each driver object is registered by its size."""
        w = self.work
        body = (w / "driver.c").read_text()
        parse_call = D.parse_call
        line = D.read_drivers_txt(self.example_dir.resolve().parent.parent / "_tools" / "drivers.txt")[self.spec.example]
        regs: List[str] = []
        ptrs: List[str] = []
        for ci, (ctext, call) in enumerate(zip(line.calls, self.spec.calls)):
            fn, args = parse_call(ctext)
            actual = []
            for j, (a, txt) in enumerate(zip(call["args"], args)):
                if D.parse_ctype(a["ctype"]).kind == "p":
                    actual.append(f"cqd_ptr[{len(ptrs)}]")
                    ptrs.append(txt)
                    ident = D._ident_of(txt)
                    if ident:
                        regs.append(f"__cqd_reg((void *)&{ident}, sizeof({ident}));")
                else:
                    actual.append(f"cqd_a{j}")
            body = body.replace(f"CQD_CALL_{ci};", f"(void){fn}({', '.join(actual)});")
        body = body.replace("    __cqd_globals();", "    __cqd_globals();\n    " + " ".join(sorted(set(regs)))
                            + "".join(f"\n    cqd_ptr[{k}] = (void *)({e});" for k, e in enumerate(ptrs)))
        (w / "driver.c").write_text(body)

    def _compile(self, src: str, *flags: str) -> str:
        """One clang start per input (several inputs in one clang call each cost a start of their own)."""
        w = self.work
        obj = str(w / (Path(src).stem + ".o"))
        r = subprocess.run([str(LLVM_BIN / "clang"), *_CC, "-c", str(w / src), *flags, "-o", obj],
                           capture_output=True, text=True)
        if r.returncode != 0:
            D.unimplemented(f"{self.spec.example}: probe build failed ({src}):\n{r.stderr[-3000:]}")
        return obj

    def _compile_cached(self, src: str) -> str:
        """_compile, its object kept in the sample cache by content: the probe module is often the same for the entries
        of one program (cqcheck user), whose drivers differ."""
        text = (self.work / src).read_bytes()
        h = hashlib.sha256(b"\0".join([_PROBE_VERSION.encode(), str(LLVM_BIN).encode(), " ".join(_CC).encode(), text]))
        final = _cache_dir() / "probe" / f"{h.hexdigest()[:24]}.o"
        if final.exists():
            from cqcheck import cachegc
            cachegc.used(final)
            return str(final)
        obj = self._compile(src)
        final.parent.mkdir(parents=True, exist_ok=True)
        tmp = final.with_name(f"{final.name}.{os.getpid()}.{threading.get_ident()}.tmp")
        shutil.copy2(obj, tmp)
        os.replace(tmp, final)
        return obj

    def _link(self):
        w = self.work
        # the two compiles are independent: run side by side (cq-8m6v); a failure is reported as the
        # first in this order would be
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(max_workers=2) as ex:
            fp = ex.submit(self._compile_cached, "probe.ll")
            fd = ex.submit(self._compile, "driver.c", "-include", "stdbool.h")
        objs = [fp.result(), fd.result(), str(_rt_object())]
        if self.fx:
            # ruling Q5: getline's buffer and fgetln's line are heap blocks of the program, registered as its own are
            (w / "fx_probe.c").write_text('#define FX_LOG(line, n) ((void)0)\n'
                                          '#include <stdlib.h>\n'
                                          'void __cqd_reg(void *, unsigned long long);\n'
                                          'static void *cqd_fx_realloc(void *p, size_t n) {\n'
                                          '  void *q = realloc(p, n); if (q) __cqd_reg(q, n); return q; }\n'
                                          '#define CQ_FX_REALLOC cqd_fx_realloc\n'
                                          f'#include "{D.REPO / "checker" / "oracle" / "fx_call.h"}"\n')
            objs.append(self._compile("fx_probe.c"))
        r = subprocess.run(_ld_command(objs, str(self.exe)), capture_output=True, text=True)
        if r.returncode != 0:
            undef = re.findall(r'^\s+"_([^"]+)", referenced from', r.stderr, re.M)
            if undef:
                (w / "extra.ll").write_text(_stub_module_header(self.mod) + _undefined_stubs(self.mod, undef))
                objs.append(self._compile("extra.ll"))
                r = subprocess.run(_ld_command(objs, str(self.exe)), capture_output=True, text=True)
            if r.returncode != 0:
                D.unimplemented(f"{self.spec.example}: probe build failed:\n{r.stderr[-3000:]}")

    def _start(self) -> subprocess.Popen:
        if self.proc is None or self.proc.poll() is not None:
            # a session of its own: a kill reaches the server's worker too, which holds the pipe
            self.proc = subprocess.Popen([str(self.exe)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                         stderr=subprocess.DEVNULL, cwd=str(self.work), start_new_session=True)
        return self.proc

    @staticmethod
    def _kill(pr: subprocess.Popen) -> None:
        try:
            os.killpg(pr.pid, signal.SIGKILL)
        except OSError:
            pass
        try:
            pr.kill()
        except OSError:
            pass

    def close(self) -> None:
        pr, self.proc = self.proc, None
        if pr is not None:
            try:
                pr.stdin.close()
            except OSError:
                pass
            try:
                pr.wait(timeout=10)
            except subprocess.TimeoutExpired:
                self._kill(pr)
                pr.wait()
            pr.stdout.close()

    def __enter__(self) -> "ProbeBuild":
        return self

    def __exit__(self, *exc) -> None:
        self.close()

    def run(self, samples: Sequence[dict], hdrcap: Optional[int] = None, hang_s: Optional[int] = None) -> List["Obs"]:
        """One observation per sample, from one batch on the probe server: each sample ends as
        `timeout` past `hdrcap` loop-header executions (default hdr_cap(), the cost budget) and raises
        ProbeError past `hang_s` CPU seconds (default HANG_CPU_S)."""
        if not samples:
            return []
        hang = int(hang_s or HANG_CPU_S)
        lines = [f"B {len(samples)} {int(hdrcap or hdr_cap())} {hang}"]
        for s in samples:
            args = [(("c:" + ",".join(D.split_ptr(v)[1]) if D.split_ptr(v)[1] else "-")
                     if D.parse_ctype(a["ctype"]).kind == "p" else v)
                    for a, v in zip(self.spec.calls[s["call"]]["args"], s["args"])]
            lines.append(" ".join([str(s["call"])] + args))
        pr = self._start()
        # The server reads the whole batch before it writes anything; the output comes back in large
        # reads up to its closing "D" line (the server writes nothing past it until the next batch,
        # so the raw reads never take a later batch's bytes). The only wall-clock limit is the hang
        # guard: HANG_WALL_S with no byte from the server raises ProbeError; it never decides a
        # sample (cq-ir5z).
        fd = pr.stdout.fileno()
        buf = bytearray()
        done = False
        werr = ""
        try:
            try:
                pr.stdin.write(("\n".join(lines) + "\n").encode())
                pr.stdin.flush()
            except (BrokenPipeError, OSError) as e:
                werr = f"; writing the batch: {e}"
            while True:
                ready, _, _ = select.select([fd], [], [], max(HANG_WALL_S, hang + 60))
                if not ready:
                    raise ProbeError(f"{self.spec.example}: probe server: no output for {max(HANG_WALL_S, hang + 60)} s "
                                     f"(hang guard, cq-ir5z) in a batch of {len(samples)}")
                chunk = os.read(fd, 1 << 20)
                if not chunk:
                    break
                buf += chunk
                if buf.endswith(b"\nD\n") or buf == b"D\n":
                    del buf[-2:]
                    done = True
                    break
        except BaseException:
            self._kill(pr)
            self.proc = None
            raise
        if not done:
            self._kill(pr)
            self.proc = None
            raise ProbeError(f"{self.spec.example}: probe server ended inside a batch of {len(samples)} "
                             f"(exit {pr.wait()}{werr})")
        obs = [Obs() for _ in samples]
        self._parse(buf.decode(errors="replace"), obs)
        for k, o in enumerate(obs):
            if o.end == "ambiguous":
                D.unimplemented(f"{self.spec.example}: sample {samples[k]}: an access at an address two objects share "
                                f"(a zero-size object at the base of another) through a pointer whose provenance the "
                                f"probe does not carry (cq-kr9h): no object is chosen by preference")
            if o.end == "hang":
                raise ProbeError(f"{self.spec.example}: sample {samples[k]} ran {hang} s of CPU time "
                                 f"in the probe build (hang guard, cq-ir5z)")
        return obs

    @staticmethod
    def _parse(text: str, obs: List["Obs"]) -> None:
        # cq-hfj9: a "p" record stays the text of its eight hex words until a reader asks for its site
        # (SiteRecs): a search caches every observation, and as tuples of ints musl tgamma's held 2 GB
        cur = None
        ps: Dict[int, List[str]] = {}
        ms: Dict[int, List[str]] = {}

        def close():
            if cur is not None:
                cur.p = SiteRecs(ps, False)
                cur.m = SiteRecs(ms, True)
        for ln in text.splitlines():
            w = ln.split(None, 2)
            if not w:
                continue
            k = w[0]
            if k == "S":
                close()
                ps, ms = {}, {}
                cur = obs[int(w[1])]
                cur.ran = True
            elif cur is None:
                continue
            elif k == "p":
                b = bytes.fromhex(w[2])         # eight 64-bit words, 16 hex digits each
                if len(b) != 64:
                    raise ProbeError(f"probe record with {len(b)} bytes, not 64: {ln!r}")
                lst = ps.get(int(w[1]))
                if lst is None:
                    ps[int(w[1])] = [b]
                else:
                    lst.append(b)
            elif k == "m":
                w = ln.split()
                if w[2] != "?":
                    off, size, nb = int(w[2]), int(w[3]), int(w[4])
                    if off < 0 or off + nb > size:
                        cur.oob.add(int(w[1]))
                    ms.setdefault(int(w[1]), []).append(f"{off} {size}")
            elif k == "mi":
                cur.oob.add(-1)
            elif k == "t":
                w = ln.split()
                cur.t.setdefault(int(w[1]), []).append(int(w[2]))
            elif k == "E":
                w = ln.split()
                cur.end = w[1]
                cur.code = int(w[2])
                cur.hdrs = int(w[3])
        close()


class SiteRecs:
    """An observation's records per site (Obs.p, Obs.m), read like the dict of lists of tuples it
    stands for (get, [], items, values, keys, in, iteration over the site ids, len): a site's records
    come back as a fresh list of tuples, a "p" record (a, b, c, r) of 128-bit values, an "m" record
    (offset, size). Kept packed, one buffer per observation (cq-hfj9): a search caches every
    observation it makes, and as tuples of ints musl tgamma's held 2 GB (five objects per record)."""
    __slots__ = ("_ids", "_start", "_buf", "_mem")
    _P = struct.Struct(">8Q")     # a "p" record: a0 a1 b0 b1 c0 c1 r0 r1, the low word first per value

    def __init__(self, d: Dict[int, list], mem: bool):
        import array
        ids, start, n = array.array("q"), array.array("q"), 0
        for sid, recs in d.items():
            ids.append(sid)
            start.append(n)
            n += len(recs)
        start.append(n)
        self._ids, self._start, self._mem = ids, start, mem
        # p: the 64-byte records back to back; m: "offset size" lines
        self._buf = "\n".join(r for recs in d.values() for r in recs) if mem else \
            b"".join(r for recs in d.values() for r in recs)

    def _at(self, k: int) -> list:
        i, j = self._start[k], self._start[k + 1]
        if self._mem:
            lines = self._buf.split("\n")[i:j]
            return [(int(a), int(b)) for a, b in (ln.split() for ln in lines)]
        return [(r[0] | r[1] << 64, r[2] | r[3] << 64, r[4] | r[5] << 64, r[6] | r[7] << 64)
                for r in self._P.iter_unpack(self._buf[64 * i:64 * j])]

    def _index(self, sid) -> int:
        try:
            return self._ids.index(sid)
        except (ValueError, TypeError, OverflowError):
            return -1

    def get(self, sid, default=None):
        k = self._index(sid)
        return default if k < 0 else self._at(k)

    def __getitem__(self, sid):
        k = self._index(sid)
        if k < 0:
            raise KeyError(sid)
        return self._at(k)

    def __contains__(self, sid) -> bool:
        return self._index(sid) >= 0

    def __iter__(self):
        return iter(self._ids.tolist())

    def keys(self):
        return self._ids.tolist()

    def items(self):
        return [(sid, self._at(k)) for k, sid in enumerate(self._ids)]

    def values(self):
        return [self._at(k) for k in range(len(self._ids))]

    def __len__(self) -> int:
        return len(self._ids)

    def __bool__(self) -> bool:
        return len(self._ids) > 0


def _stub_module_header(mod: D.Module) -> str:
    out = []
    for ln in mod.lines:
        if ln.startswith("target ") or (ln.startswith("%") and "= type" in ln):
            out.append(ln)
    return "\n".join(out) + "\n"


def _zero_of(ty: str) -> str:
    if ty == "void":
        return ""
    if int_width(ty):
        return "0"
    if ty in ("half", "float", "double"):
        return "0.0"
    if ty == "x86_fp80":
        return "0xK00000000000000000000"
    if ty == "ptr":
        return "null"
    return "zeroinitializer"


def _stub_for(decl: str, identity: bool) -> str:
    m = re.match(r"declare\s+(.*?)\s*(@[-\w.$]+)\((.*)\)", D.strip_comment(decl))
    ret_words = [w for w in m.group(1).split() if w not in ("noundef", "zeroext", "signext", "dso_local", "nonnull")]
    ret = ret_words[-1] if ret_words else "void"
    params = [split_type(p)[0] for p in D.split_operands(m.group(3)) if p != "..."]
    ps = ", ".join(f"{t} %a{i}" for i, t in enumerate(params))
    if ret == "void":
        body = "ret void"
    elif identity:
        body = f"ret {ret} %a0"
    else:
        body = f"ret {ret} {_zero_of(ret)}"
    return f"define {ret} {m.group(2)}({ps}) {{\n  {body}\n}}"


def _undefined_stubs(mod: D.Module, names: List[str]) -> str:
    out = []
    for n in names:
        g = "@" + n
        if g in mod.declares:
            out.append(_stub_for(mod.declares[g], identity=False).replace("define ", "define weak ", 1))
        elif g in mod.globals:
            m = re.search(r"\bexternal\s+(?:local_unnamed_addr\s+|unnamed_addr\s+)*(?:global|constant)\s+(.*)$",
                          D.strip_comment(mod.globals[g]))
            if not m:
                D.unimplemented(f"undefined global {n}")
            ty, _ = split_type(m.group(1))
            out.append(f"{g} = weak global {ty} zeroinitializer")
        elif n.startswith("cqrt_"):
            out.append(f"define weak i32 {g}(i1 %a) {{\n  ret i32 0\n}}")
        else:
            D.unimplemented(f"undefined symbol {n} in the probe build")
    return "\n".join(out) + "\n"


@dataclass
class Obs:
    ran: bool = False
    end: str = "lost"
    code: int = 0
    p: Dict[int, List[Tuple[int, int, int, int]]] = field(default_factory=dict)
    m: Dict[int, List[Tuple[int, int]]] = field(default_factory=dict)
    t: Dict[int, List[int]] = field(default_factory=dict)
    # the mem site whose access would have left its object (-1: a memory intrinsic's destination);
    # the sample ended there, before the access (end "oob", cq-ir5z)
    oob: Set[int] = field(default_factory=set)
    hdrs: int = 0           # loop-header executions when the sample ended
    # cq-b19i: the probe runs the C program without the K cutoff. A sample whose probe run left an
    # object at a classical site is run in the C oracle, which cuts quantum-exit loops and
    # quantum-depth recursions at K as the circuit does (CR §6); cap_ok is True when that run
    # stopped at the cutoff (outcome cap:<loop>) with no access outside an object (no oob-load /
    # oob-store note): the out-of-object access lay past the cutoff, so the sample is in the domain.
    cap_ok: bool = False

    @property
    def returned(self) -> bool:
        return self.end == "exit"

    @property
    def ended(self) -> bool:
        """cq-yd85w: the C program ended by a return, exit, _exit, _Exit, abort, a trap or a failed assert (CR rule 16's
        noreturn calls): no LLVM-undefined end."""
        return self.end in ("exit", "abort")


# ------------------------------------------------------------------------------------------------
# §2 rows
# ------------------------------------------------------------------------------------------------

@dataclass
class Row:
    site: Site
    row: str                      # CR §2 row name
    rel: List[int]                # operand slots the row depends on
    hit: Callable[[Tuple[int, int, int, int]], bool]
    dist: Callable[[Tuple[int, int, int, int]], float]
    traps: bool = False           # the native instruction faults on this input (probe build only)


def _signed(v: int, w: int) -> int:
    v &= (1 << w) - 1
    return v - (1 << w) if v >> (w - 1) else v


def _fpw(t: str) -> int:
    return _SCALAR_FP.get(t, 0)


def rows_for(site: Site) -> List[Row]:
    out: List[Row] = []
    W = site.width
    m = (1 << W) - 1 if W else 0
    k = site.kind
    if k == "div":
        out.append(Row(site, f"{site.op}(a, 0)", [1], lambda r: r[1] & m == 0,
                       lambda r: min(r[1] & m, (-r[1]) & m), traps=True))
        if site.op in ("sdiv", "srem"):
            mn = 1 << (W - 1)
            out.append(Row(site, f"{site.op}(INT_MIN, -1)", [0, 1],
                           lambda r: r[0] & m == mn and r[1] & m == m,
                           lambda r: (abs(_signed(r[0], W) + mn) > 0) + (abs(_signed(r[1], W) + 1) > 0) +
                           min(abs(_signed(r[0], W) + mn), 1 << 62) / float(1 << 63), traps=True))
    elif k in ("shift", "fsh"):
        s = 1 if k == "shift" else 2
        name = "shl/lshr/ashr" if k == "shift" else "fshl/fshr"
        out.append(Row(site, f"{name} amount = W", [s], lambda r: r[s] & m == W, lambda r: abs((r[s] & m) - W)))
        out.append(Row(site, f"{name} amount > W", [s], lambda r: r[s] & m > W,
                       lambda r: 0 if r[s] & m > W else W + 1 - (r[s] & m)))
    elif k == "fptoi":
        fw = _fpw(site.types[0])
        fam = "fptosi/fptoui from f80" if fw == 80 else "fptosi/fptoui from f16/f32/f64"
        lo = -(1 << (site.to_bits - 1)) if site.to_signed else 0
        hi = (1 << (site.to_bits - 1)) - 1 if site.to_signed else (1 << site.to_bits) - 1

        def rng(r):
            kd, val = fp_kind(r[0], fw)
            if kd in ("norm", "sub", "zero"):
                tv = math.trunc(val)
                return lo <= tv <= hi
            return None

        def rdist(r):
            kd, val = fp_kind(r[0], fw)
            if kd not in ("norm", "sub", "zero"):
                return 1e300
            tv = math.trunc(val)
            return 0 if (tv < lo or tv > hi) else float(min(tv - lo + 1, hi - tv + 1))
        out.append(Row(site, f"{fam}: NaN", [0], lambda r: fp_class(r[0], fw) == "nan",
                       lambda r: 0 if fp_class(r[0], fw) == "nan" else 1))
        out.append(Row(site, f"{fam}: +-Inf", [0], lambda r: fp_class(r[0], fw) == "inf",
                       lambda r: 0 if fp_class(r[0], fw) == "inf" else 1))
        out.append(Row(site, f"{fam}: out of range", [0], lambda r: rng(r) is False, rdist))
        if fw == 80:
            out.append(Row(site, "f80 non-canonical operand", [0], lambda r: fp_class(r[0], 80) == "noncanon",
                           lambda r: 0 if fp_class(r[0], 80) == "noncanon" else 1))
    elif k in ("fpres", "frem", "minmax"):
        n = len(site.types)
        fws = [_fpw(t) for t in site.types]
        if not all(fws):
            return out

        def kinds(r):
            return [fp_class(r[i], fws[i]) for i in range(n)]
        if k == "fpres":
            rw = fws[0]
            out.append(Row(site, f"{site.op} NaN operand", list(range(n)), lambda r: "nan" in kinds(r),
                           lambda r: 0 if "nan" in kinds(r) else 1))
            def inv_dist(r):
                ks = kinds(r)
                if "nan" not in ks and fp_class(r[3], rw) == "nan":
                    return 0
                # graded: an invalid operation needs infinities or zeros among its operands
                return 1 - 0.25 * sum(1 for x in ks if x in ("inf", "zero"))
            out.append(Row(site, f"{site.op} invalid (default NaN)", list(range(n)),
                           lambda r: "nan" not in kinds(r) and fp_class(r[3], rw) == "nan", inv_dist))
        elif k == "frem":
            out.append(Row(site, "frem(x, 0)", [1], lambda r: kinds(r)[1] == "zero", lambda r: 0 if kinds(r)[1] == "zero" else 1))
            out.append(Row(site, "frem(+-Inf, y)", [0], lambda r: kinds(r)[0] == "inf", lambda r: 0 if kinds(r)[0] == "inf" else 1))
            out.append(Row(site, "frem(x, +-Inf)", [1], lambda r: kinds(r)[1] == "inf", lambda r: 0 if kinds(r)[1] == "inf" else 1))
            out.append(Row(site, "frem NaN operand", [0, 1], lambda r: "nan" in kinds(r), lambda r: 0 if "nan" in kinds(r) else 1))
        else:
            out.append(Row(site, f"{site.op} NaN operand", [0, 1], lambda r: "nan" in kinds(r),
                           lambda r: 0 if "nan" in kinds(r) else 1))
            sb = [_fp_storage(w) - 1 for w in fws]
            out.append(Row(site, f"{site.op} +0 vs -0", [0, 1],
                           lambda r: kinds(r) == ["zero", "zero"] and (r[0] >> sb[0]) & 1 != (r[1] >> sb[1]) & 1,
                           lambda r: 0 if (kinds(r) == ["zero", "zero"] and (r[0] >> sb[0]) & 1 != (r[1] >> sb[1]) & 1) else 1))
        if 80 in fws:
            out.append(Row(site, "f80 non-canonical operand", list(range(n)),
                           lambda r: any(fws[i] == 80 and fp_class(r[i], 80) == "noncanon" for i in range(n)),
                           lambda r: 0 if any(fws[i] == 80 and fp_class(r[i], 80) == "noncanon" for i in range(n)) else 1))
    elif k == "ctz":
        out.append(Row(site, f"{site.op.split('.')[1]}(0)", [0], lambda r: r[0] & m == 0, lambda r: min(r[0] & m, 1 << 60)))
    elif k == "abs":
        mn = 1 << (W - 1)
        out.append(Row(site, "abs(INT_MIN)", [0], lambda r: r[0] & m == mn, lambda r: abs(_signed(r[0], W) + mn)))
    elif k == "angle":
        out.append(Row(site, "rotation angle NaN", [0], lambda r: fp_class(r[0], 64) == "nan",
                       lambda r: 0 if fp_class(r[0], 64) == "nan" else 1))
        out.append(Row(site, "rotation angle +-Inf", [0], lambda r: fp_class(r[0], 64) == "inf",
                       lambda r: 0 if fp_class(r[0], 64) == "inf" else 1))
    elif k == "mem" and not site.classical:
        # r = (offset, size, 0, 0) for memory sites. CR §2's index >= n rows are the QROM/QRAM
        # rows (a quantum offset) and rule 21's fat-pointer load; a classical-offset access of a
        # classical pointer has no row: past its object it is outside the program's domain.
        out.append(Row(site, f"{site.op} index = n", [], lambda r: r[0] == r[1],
                       lambda r: abs(r[0] - r[1])))
        out.append(Row(site, f"{site.op} index > n", [], lambda r: r[0] > r[1] or r[0] < 0,
                       lambda r: 0 if (r[0] > r[1] or r[0] < 0) else r[1] - r[0] + 1))
    return out


def ub_row(row: Row) -> bool:
    """A CR §2 row whose input is undefined behaviour or poison as LLVM defines it: outside the
    domain (owner ruling 2026-10-28, CLAUDE.md Domain: whatever LLVM does, we do). Never sampled,
    never compared. Rows LLVM defines (IEEE NaN/Inf results, fshl/fshr amounts mod W, ctlz/cttz/abs
    without their poison flag, rotation angles) stay."""
    k = row.site.kind
    if k == "div":
        return True
    if k == "shift":
        return True
    if k == "fptoi":
        return not row.row.startswith("f80 non-canonical")
    return False


# cq-hfj9: per rows_by_site table (by identity; the tables are built once and never changed), the
# ub_row rows of each site that has one. A search tests every observation against them; asking ub_row
# of every row of every observed site each time was most of a search's time (erff).
_UB_ROWS: Dict[int, Tuple[Dict[int, List[Row]], Dict[int, List[Row]]]] = {}


def _ub_rows(rows_by_site: Dict[int, List[Row]]) -> Dict[int, List[Row]]:
    hit = _UB_ROWS.get(id(rows_by_site))
    if hit is not None and hit[0] is rows_by_site:
        return hit[1]
    ub = {sid: us for sid, rows in rows_by_site.items() if (us := [row for row in rows if ub_row(row)])}
    _UB_ROWS[id(rows_by_site)] = (rows_by_site, ub)
    return ub


def _ub(o: "Obs", rows_by_site: Dict[int, List[Row]]) -> bool:
    """The sample executes an operation whose operands hit an LLVM-undefined row (ub_row), or reaches `unreachable`."""
    if o.end == "ub":                      # an `unreachable` was reached (cq-by8qu)
        return True
    ub = _ub_rows(rows_by_site)
    if not ub:
        return False
    for sid, rows in ub.items():
        recs = o.p.get(sid)
        if recs:
            for row in rows:
                if any(row.hit(r) for r in recs):
                    return True
    return False


def _records(o: Obs, site: Site) -> List[Tuple[int, int, int, int]]:
    if site.kind == "mem":
        return [(off, size, 0, 0) for off, size in o.m.get(site.id, [])]
    return o.p.get(site.id, [])


OUT_OF_OBJECT = ("an access at or past its object's end is outside the C program's domain "
                 "(cq-nqna, orchestrator decision): no kept input hits it")


def static_reason(row: Row) -> Optional[str]:
    """The reason a row can never be hit: a mem row (OUT_OF_OBJECT), or a row every operand of
    which is a constant."""
    if row.site.kind == "mem":
        return OUT_OF_OBJECT
    if not row.rel:
        return None
    c = row.site.consts
    if any(c.get(i) is None for i in row.rel):
        return None
    probe = [0, 0, 0, 0]
    for i in row.rel:
        probe[i] = c[i]
    try:
        if row.hit(tuple(probe)):
            return None
    except Exception:  # noqa: BLE001 - a row that cannot evaluate on constants is searched
        return None
    vals = ", ".join(f"operand {i} is the constant {hex(c[i])}" for i in row.rel)
    return vals


# ------------------------------------------------------------------------------------------------
# Sample generation
# ------------------------------------------------------------------------------------------------

def _example_seed(example: str) -> int:
    return SEED ^ int(hashlib.sha256(example.encode()).hexdigest()[:8], 16)


class Gen:
    def __init__(self, spec: DriverSpec, baselines: List[List[str]]):
        self.spec = spec
        self.base = baselines
        self.cts = [[D.parse_ctype(a["ctype"]) for a in c["args"]] for c in spec.calls]
        self.samples: List[dict] = []
        self.index: Dict[Tuple[int, Tuple[str, ...]], int] = {}

    def add(self, call: int, args: Sequence[str]) -> int:
        key = (call, tuple(args))
        if key not in self.index:
            self.index[key] = len(self.samples)
            self.samples.append({"call": call, "args": list(args)})
        return self.index[key]

    def add_subst(self, call: int, args: Sequence[str], subst: Dict[str, object]) -> int:
        """A sample with cq_theta substitutions (cq-6m2); kept out of `index`, which the searches
        read by (call, args)."""
        if not subst:
            return self.add(call, args)
        if not hasattr(self, "sindex"):
            self.sindex: Dict[Tuple[int, Tuple[str, ...], str], int] = {}
        key = (call, tuple(args), json.dumps(subst, sort_keys=True))
        if key not in self.sindex:
            self.sindex[key] = len(self.samples)
            self.samples.append({"call": call, "args": list(args), "subst": dict(subst)})
        return self.sindex[key]

    def quantum_slots(self, call: int) -> List[int]:
        return [j for j, a in enumerate(self.spec.calls[call]["args"])
                if a["quantum"] and self.cts[call][j].kind != "p"]

    def classical_slots(self, call: int) -> List[int]:
        return [j for j, a in enumerate(self.spec.calls[call]["args"])
                if not a["quantum"] and self.cts[call][j].kind != "p"]

    def fill_slots(self, call: int) -> List[Tuple[int, int]]:
        """(argument, element) of every element behind a quantum pointer argument with a fill
        (drivers.py "Driver objects"): memory-borne quantum inputs, sampled like the scalar ones."""
        return [(j, k) for j, a in enumerate(self.spec.calls[call]["args"]) if a.get("fill")
                for k in range(a["fill"]["n"])]

    def slot_ctype(self, call: int, slot) -> D.CType:
        if isinstance(slot, tuple):
            return D.fill_ctype(self.spec.calls[call]["args"][slot[0]]["fill"])
        return self.cts[call][slot]

    def has_driver_object(self, call: int) -> bool:
        return any(ct.kind == "p" for ct in self.cts[call])

    def with_values(self, call: int, vals: Dict[object, int]) -> List[str]:
        return self.set_values(call, self.base[call], vals)

    def set_values(self, call: int, args: Sequence[str], vals: Dict[object, int]) -> List[str]:
        a = list(args)
        for j, v in vals.items():
            if isinstance(j, tuple):          # an element (argument, element): in the pointer value
                fill = self.spec.calls[call]["args"][j[0]]["fill"]
                expr, cv = D.split_ptr(a[j[0]])
                cv = list(cv) if cv is not None else ["0x0"] * fill["n"]
                cv[j[1]] = hexw(D.fill_ctype(fill), v)
                a[j[0]] = D.ptr_with_fill(expr, cv)
            else:
                a[j] = hexw(self.cts[call][j], v)
        return a

    def classical_domain(self, call: int, j: int) -> Tuple[int, int]:
        """Integer classical arguments: around the drivers.txt value. In a call that passes a driver
        object the value bounds what the call reads of it, so the domain is [0, value]."""
        ct = self.cts[call][j]
        b = int(self.base[call][j], 16)
        if ct.signed:
            b = _signed(b, ct.bits)
        tmin = -(1 << (ct.bits - 1)) if ct.signed else 0
        tmax = (1 << (ct.bits - 1)) - 1 if ct.signed else (1 << ct.bits) - 1
        if ct.bits == 1:
            return 0, 1
        if self.has_driver_object(call) and b > 0:
            return 0, b
        lo = b if b < 0 else 0
        hi = max(2 * abs(b), 8)
        return max(lo, tmin), min(hi, tmax)

    def random_quantum(self, rng: random.Random, ct: D.CType) -> int:
        w = ct.storage_bits
        if ct.kind == "i":
            if ct.bits == 1:
                return rng.randrange(2)
            if rng.random() < 0.5:
                return rng.getrandbits(ct.bits)
            return rng.randrange(-16, 17) & ((1 << ct.bits) - 1)
        if rng.random() < 0.5:
            b = rng.getrandbits(w)
            if ct.bits == 80:
                b |= 1 << 63 if (b >> 64) & 0x7fff else 0     # canonical explicit integer bit
            return b
        x = rng.uniform(-16, 16)
        return {32: f32_bits, 64: f64_bits, 80: f80_from_float}[ct.bits](x)

    def random_classical(self, rng: random.Random, call: int, j: int) -> int:
        ct = self.cts[call][j]
        if ct.kind == "i":
            lo, hi = self.classical_domain(call, j)
            return rng.randint(lo, hi) & ((1 << ct.bits) - 1)
        x = rng.uniform(-2 * math.pi, 2 * math.pi)
        return {32: f32_bits, 64: f64_bits, 80: f80_from_float}[ct.bits](x)


def _cross(sets: List[List[int]], limit: int) -> List[List[int]]:
    total = 1
    for s in sets:
        total *= len(s)
    if total <= limit:
        out = [[]]
        for s in sets:
            out = [o + [v] for o in out for v in s]
        return out
    return []


def per_call_classes(g: Gen, rng: random.Random) -> Dict[str, dict]:
    spec = g.spec
    edge, specials, exhaustive, rq = {}, {}, {}, {}
    for ci, call in enumerate(spec.calls):
        key = str(ci)
        qs = g.quantum_slots(ci) + g.fill_slots(ci)
        cts = {j: g.slot_ctype(ci, j) for j in qs}
        cts.update(enumerate(g.cts[ci]))
        pointee = [j for j, a in enumerate(call["args"]) if a["quantum"] and cts[j].kind == "p"]
        why_none = ("no scalar argument of this call flows into a cq_theta_* register"
                    + (f"; the quantum input is the memory behind argument {pointee[0]} "
                       f"(drivers.txt: {g.base[ci][pointee[0]]}), whose values the drivers.txt setup fixes"
                       if pointee else "; every cq_theta_* register is computed inside the program"))
        if not qs:
            edge[key] = {"empty": why_none}
            specials[key] = {"empty": why_none}
            exhaustive[key] = {"samples": [g.add(ci, g.base[ci])], "bits": 0,
                               "note": "no quantum scalar input: the one input is the drivers.txt call"}
            rq[key] = {"empty": why_none}
        else:
            # edge
            sets = [int_edges(cts[j]) if cts[j].kind == "i" else fp_edges(cts[j]) for j in qs]
            combos = _cross(sets, CROSS_LIMIT)
            idx = []
            if combos:
                for c in combos:
                    idx.append(g.add(ci, g.with_values(ci, dict(zip(qs, c)))))
            else:
                for j, s in zip(qs, sets):
                    for v in s:
                        idx.append(g.add(ci, g.with_values(ci, {j: v})))
                for t in range(max(len(s) for s in sets)):
                    idx.append(g.add(ci, g.with_values(ci, {j: s[t % len(s)] for j, s in zip(qs, sets)})))
            edge[key] = {"samples": sorted(set(idx))}
            # specials
            fq = [j for j in qs if cts[j].kind == "f"]
            if not fq:
                specials[key] = {"empty": "no floating-point quantum input in this call"}
            else:
                ssets = [fp_specials(cts[j]) for j in fq]
                combos = _cross(ssets, CROSS_LIMIT)
                idx = []
                if combos:
                    for c in combos:
                        idx.append(g.add(ci, g.with_values(ci, dict(zip(fq, c)))))
                else:
                    for j, s in zip(fq, ssets):
                        for v in s:
                            idx.append(g.add(ci, g.with_values(ci, {j: v})))
                specials[key] = {"samples": sorted(set(idx))}
            # exhaustive
            bits = sum(cts[j].bits for j in qs)
            if exhaustive_ok(bits):
                idx = []
                for n in range(1 << bits):
                    vals, sh = {}, 0
                    for j in qs:
                        vals[j] = (n >> sh) & ((1 << cts[j].bits) - 1)
                        sh += cts[j].bits
                    idx.append(g.add(ci, g.with_values(ci, vals)))
                exhaustive[key] = {"samples": idx, "bits": bits}
            else:
                exhaustive[key] = {"empty": f"the quantum inputs of this call total {bits} bits > {exhaustive_bits()}"}
            # random over the quantum inputs
            idx = []
            for _ in range(n_random_quantum()):
                idx.append(g.add(ci, g.with_values(ci, {j: g.random_quantum(rng, cts[j]) for j in qs})))
            rq[key] = {"samples": sorted(set(idx))}
    return {"edge": edge, "specials": specials, "exhaustive": exhaustive, "rq": rq}


# ------------------------------------------------------------------------------------------------
# cq_theta substitution classes (cq-6m2, cq-arch Z4)
# ------------------------------------------------------------------------------------------------

MAX_REACH_SLOTS = 64        # per-reach values listed per site (later reaches cycle through them)
_F16_EDGES = [0x0000, 0x3c00, 0xbc00, 0x7bff, 0xfbff, 0x0400, 0x8400]
_F16_SPECIALS = [0x0000, 0x8000, 0x7c00, 0xfc00, 0x7e00, 0xfe45, 0x7d00, 0x0001]


def site_edges(ct: D.CType) -> List[int]:
    if ct.kind == "i":
        return int_edges(ct)
    return _F16_EDGES if ct.bits == 16 else fp_edges(ct)


def site_specials(ct: D.CType) -> List[int]:
    return _F16_SPECIALS if ct.bits == 16 else fp_specials(ct)


def site_random(rng: random.Random, ct: D.CType) -> int:
    if ct.kind == "f" and ct.bits == 16:
        return rng.getrandbits(16) if rng.random() < 0.5 else \
            struct.unpack("<H", struct.pack("<e", rng.uniform(-16, 16)))[0]
    return Gen.random_quantum(None, rng, ct)    # type: ignore[arg-type]


def _site_hex(st: "D.ThetaSite", v: int) -> str:
    return "0x%x" % (v & ((1 << {"f16": 16, "bf16": 16, "f32": 32, "f64": 64, "f80": 80}.get(
        st.w, int(st.w[1:]) if st.w.startswith("i") else 128)) - 1))


def exhaustive_ok(bits: int) -> bool:
    """The one exhaustive bound (argument and substitution classes alike): at most 8 bits, 16 in the
    on-demand full mode."""
    return bits <= exhaustive_bits()


REACH_BASES = 2     # reaching samples per cq_theta site the drivers.txt call does not reach (cq-15cu)


def theta_reaches(spec: DriverSpec, example_dir: Path, sites: Dict[int, List["D.ThetaSite"]],
                  g: Optional["Gen"] = None) -> Tuple[Dict[int, Dict[str, int]],
                                                       Dict[int, Dict[str, List[Tuple[List[str], Optional[int]]]]]]:
    """(call -> {site key: reaches}, call -> {site key: [(reaching args, variant), ...]}): the most reaches of
    each cq_theta site in the C oracle over the drivers.txt sample of that call with cq_theta the
    identity, and with every substituted site at 1 and at all ones (a site under a control on
    rotated registers is reached only when they read 1).

    cq-15cu: a site those probes never reach (125's site 2 under x > k) is looked for over the
    call's plain samples of `g` (the same three variants each): its reaches are the most over the
    samples reaching it, and the first REACH_BASES of them are its reaching bases, on which
    subst_classes substitutes it (variant None: the other sites unsubstituted; 1 or -1: the other
    sites at that value, as when it was reached). A site no sample reaches has no entry in either
    (the caller reports it).

    cq-obrq: a site fed by a varied argument (varied_params) that the probes reach once is counted
    over the same plain samples and variants too, since the caller substitutes it only when it is
    reached once (a site in a loop with one trip at the drivers.txt values may take more trips
    elsewhere); its bases stay those of the probes."""
    from cqcheck import oracle
    o1 = sorted(Path(example_dir).glob("*.O1.ll"))[0]
    line = D.read_drivers_txt(Path(example_dir).resolve().parent.parent / "_tools" / "drivers.txt")[spec.example]
    base = D.baseline_values(line, spec)
    probes = []
    for ci in range(len(spec.calls)):
        probes.append({"call": ci, "args": base[ci]})
        for v in (1, -1):
            if sites.get(ci):
                probes.append({"call": ci, "args": base[ci],
                               "subst": {st.key(): _site_hex(st, v) for st in sites[ci]}})
    runs = oracle.run_samples(o1, spec, probes)
    out: Dict[int, Dict[str, int]] = {ci: {} for ci in range(len(spec.calls))}
    for smp, r in zip(probes, runs):
        cnt: Dict[str, int] = {}
        for e in r.events:
            if e.get("ev") == "site" and e.get("kind") == "theta":
                k = f"{e['fn']}:{e['site']}"
                cnt[k] = cnt.get(k, 0) + 1
        for k, n in cnt.items():
            out[smp["call"]][k] = max(out[smp["call"]].get(k, 0), n)
    bases: Dict[int, Dict[str, List[Tuple[List[str], Optional[int]]]]] = {ci: {} for ci in range(len(spec.calls))}
    if g is None:
        return out, bases
    for ci in range(len(spec.calls)):
        missing = {st.key() for st in sites.get(ci, []) if not out[ci].get(st.key())}
        varied = varied_params(spec, ci)
        once = {st.key() for st in sites.get(ci, []) if st.params & varied and out[ci].get(st.key()) == 1}
        if not missing and not once:
            continue
        plain = [list(sm["args"]) for sm in g.samples if sm["call"] == ci and "subst" not in sm]
        for variant in (None, 1, -1):
            if not missing and not once:
                break
            probes = [{"call": ci, "args": a} if variant is None else
                      {"call": ci, "args": a,
                       "subst": {st.key(): _site_hex(st, variant) for st in sites[ci]}}
                      for a in plain]
            found: Set[str] = set()
            for smp, r in zip(probes, oracle.run_samples(o1, spec, probes)):
                if r.failed:
                    continue
                cnt = {}
                for e in r.events:
                    if e.get("ev") == "site" and e.get("kind") == "theta":
                        k = f"{e['fn']}:{e['site']}"
                        cnt[k] = cnt.get(k, 0) + 1
                for k in once & set(cnt):
                    out[ci][k] = max(out[ci][k], cnt[k])
                for k in missing & set(cnt):
                    out[ci][k] = max(out[ci].get(k, 0), cnt[k])
                    bs = bases[ci].setdefault(k, [])
                    if len(bs) < REACH_BASES:
                        bs.append((smp["args"], variant))
                    found.add(k)
            missing -= found
            once = {k for k in once if out[ci][k] == 1}
    return out, bases


_INVERT_DEPTH_CAP = 64


def inverted_region_sites(mod: "D.Module") -> Set[str]:
    """The keys ("fn:site") of the cq_theta sites some cq_invert region may reach (cq-mopw): a site
    on a CFG path from an __cq_invert_begin call before its matching __cq_invert_end (nesting by
    depth), and every site of a function called, or whose address is taken, at such a point, with
    the functions reachable from it. Static and conservative: any path counts."""
    def marker(ins) -> Optional[str]:
        if ins.op == "call" and ins.callee:
            k = D.site_kind(ins.callee)
            if k in ("invert_begin", "invert_end"):
                return k
        return None

    inside_fns: Set[str] = set()
    inside_sites: Set[str] = set()
    for f in mod.functions.values():
        work: List[Tuple[str, int, int]] = []            # (block, first instruction, depth)
        for b in f.order:
            for i, ins in enumerate(f.blocks[b]):
                if marker(ins) == "invert_begin":
                    work.append((b, i + 1, 1))
        seen: Set[Tuple[str, int, int]] = set()
        while work:
            b, i0, depth = work.pop()
            if (b, i0, depth) in seen or b not in f.blocks:
                continue
            seen.add((b, i0, depth))
            insts = f.blocks[b]
            for ins in insts[i0:]:
                m = marker(ins)
                if m == "invert_begin":
                    depth = min(depth + 1, _INVERT_DEPTH_CAP)
                elif m == "invert_end":
                    depth -= 1
                    if depth == 0:
                        break
                elif depth > 0:
                    inside_sites.add((f.name, ins.index))
                    if ins.op == "call" and ins.callee in mod.functions:
                        inside_fns.add(ins.callee)
                    for g in D._RE_GLOBAL.findall(ins.text):
                        if g in mod.functions:
                            inside_fns.add(g)
            else:
                for nb in insts[-1].successors() if insts else []:
                    work.append((nb, 0, depth))
    reach: Set[str] = set()
    for fn in inside_fns:
        reach |= D.reachable_functions(mod, fn)
    out: Set[str] = set()
    for f in mod.functions.values():
        ordinal = 0
        for ins in f.insts():
            if not (ins.op == "call" and ins.callee and D.site_kind(ins.callee)):
                continue
            ordinal += 1
            if ins.callee.startswith("@cq_theta_") and (f.name in reach or (f.name, ins.index) in inside_sites):
                name = f.name[1:]
                if name.startswith('"'):
                    name = name[1:-1]
                out.add(f"{name}:{ordinal - 1}")
    return out


def varied_params(spec: DriverSpec, ci: int) -> Set[Tuple[str, int]]:
    """The (function, parameter) pairs of driver call `ci` that the sampler varies as quantum
    scalars: a cq_theta site fed by one is substituted only where it is reached once (cq-lvkq)."""
    c = spec.calls[ci]
    fn = "@" + c["fn"]
    return {(fn, i) for i, a in enumerate(c["args"]) if a["quantum"] and D.parse_ctype(a["ctype"]).kind != "p"}


def subst_classes(g: Gen, rng: random.Random, sites: Dict[int, List["D.ThetaSite"]],
                  reaches: Dict[int, Dict[str, int]],
                  reach_bases: Optional[Dict[int, Dict[str, List[Tuple[List[str], Optional[int]]]]]] = None
                  ) -> Dict[str, Dict[str, dict]]:
    """Per call, the substitution samples of the edge, specials, exhaustive and random classes:
    {"edge"|"specials"|"exhaustive"|"rq": {"<call>": {"samples": [...], ...} | {"empty": why}}}.
    Calls with no substituted site get no entry. A site the drivers.txt call does not reach gets
    the edge and specials values again on each of its reaching bases (theta_reaches, cq-15cu)."""
    out: Dict[str, Dict[str, dict]] = {"edge": {}, "specials": {}, "exhaustive": {}, "rq": {}}
    for ci, sts in sites.items():
        if not sts:
            continue
        key = str(ci)
        names = [st.key() for st in sts]
        base = g.base[ci]
        cts = [st.ctype for st in sts]
        # edge / specials: one value per site for every reach
        for cls, values, which in (("edge", site_edges, sts), ("specials", site_specials,
                                                                  [st for st in sts if st.ctype.kind == "f"])):
            if not which:
                out[cls][key] = {"empty": "no floating-point register among the substituted cq_theta sites"}
                continue
            sets = [values(st.ctype) for st in which]
            combos = _cross(sets, CROSS_LIMIT)
            idx = []
            if combos:
                for c in combos:
                    idx.append(g.add_subst(ci, base, {st.key(): _site_hex(st, v) for st, v in zip(which, c)}))
            else:
                for st, vs in zip(which, sets):
                    for v in vs:
                        idx.append(g.add_subst(ci, base, {st.key(): _site_hex(st, v)}))
                for t in range(max(len(vs) for vs in sets)):
                    idx.append(g.add_subst(ci, base, {st.key(): _site_hex(st, vs[t % len(vs)])
                                                      for st, vs in zip(which, sets)}))
            out[cls][key] = {"samples": sorted(set(idx)), "subst_sites": [st.key() for st in which]}
        # exhaustive: every value of every reach (with the quantum scalar arguments) when small
        nreach = [min(MAX_REACH_SLOTS, max(1, reaches.get(ci, {}).get(st.key(), 0))) for st in sts]
        qs = g.quantum_slots(ci) + g.fill_slots(ci)      # the elements of a fill too
        sbits = sum(ct.bits * n for ct, n in zip(cts, nreach))
        abits = sum(g.slot_ctype(ci, j).bits for j in qs)
        if exhaustive_ok(sbits + abits):
            idx = []
            for n in range(1 << (sbits + abits)):
                sh, vals = 0, {}
                for j in qs:
                    vals[j] = (n >> sh) & ((1 << g.slot_ctype(ci, j).bits) - 1)
                    sh += g.slot_ctype(ci, j).bits
                sub: Dict[str, object] = {}
                for st, ct, r in zip(sts, cts, nreach):
                    vs = []
                    for _ in range(r):
                        vs.append(_site_hex(st, (n >> sh) & ((1 << ct.bits) - 1)))
                        sh += ct.bits
                    sub[st.key()] = vs[0] if r == 1 else vs
                idx.append(g.add_subst(ci, g.with_values(ci, vals), sub))
            out["exhaustive"][key] = {"samples": idx, "bits": sbits + abits, "subst_sites": names,
                                      "reaches": dict(zip(names, nreach))}
        else:
            out["exhaustive"][key] = {"empty": f"the quantum arguments ({abits} bits) and the substituted "
                                               f"cq_theta reaches ({sbits} bits: "
                                               f"{dict(zip(names, nreach))} reaches) total "
                                               f"{sbits + abits} bits > {exhaustive_bits()}"}
        # random: per-reach lists, each on a base drawn from the call's samples (the drivers.txt
        # call, the random and the classical sets), so substituted values meet varied scalars
        # (cq-3uwk: 124's controlled Ry needs x > k + i together with a substituted b)
        bases = [list(sm["args"]) for sm in g.samples if sm["call"] == ci and "subst" not in sm] or [base]
        idx = []
        for _ in range(n_random_quantum()):
            sub = {}
            for st, ct, r in zip(sts, cts, nreach):
                vs = [_site_hex(st, site_random(rng, ct)) for _ in range(max(r, 2))]
                sub[st.key()] = vs
            idx.append(g.add_subst(ci, bases[rng.randrange(len(bases))], sub))
        out["rq"][key] = {"samples": sorted(set(idx)), "subst_sites": names}
        # cq-15cu: the sites the drivers.txt call does not reach, substituted where they are reached
        rb = (reach_bases or {}).get(ci, {})
        for cls, values, kind in (("edge", site_edges, None), ("specials", site_specials, "f")):
            if "samples" not in out[cls][key]:
                continue
            for st in sts:
                if kind and st.ctype.kind != kind:
                    continue
                for b, variant in rb.get(st.key(), []):
                    for v in values(st.ctype):
                        sub = {t.key(): _site_hex(t, v if t is st else variant) for t in sts
                               if t is st or variant is not None}
                        out[cls][key]["samples"].append(g.add_subst(ci, b, sub))
            out[cls][key]["samples"] = sorted(set(out[cls][key]["samples"]))
    return out


def drop_subst_out_of_domain(g: "Gen", pc: Dict[str, dict], spec: DriverSpec, example_dir: Path,
                             sites: Optional[Dict[int, List["D.ThetaSite"]]] = None, seed: int = 0) -> None:
    """Substitution samples are not probed (the probe build has no substitution): run them in the C
    oracle and drop those that access outside an object (CLAUDE.md Domain; 76's substituted index
    0xff into icoef[4], 91, 107). The drivers.txt calls and plain samples are untouched."""
    from cqcheck import oracle
    o1 = sorted(example_dir.glob("*.O1.ll"))[0]
    sub_idx = [i for i, sm in enumerate(g.samples) if "subst" in sm]
    if not sub_idx:
        return
    # only the notes are read: trip mode, which writes no outputs (a program's large globals, per sample)
    runs = oracle.run_samples(o1, spec, [g.samples[i] for i in sub_idx], trips_only=True)
    bad = {i for i, r in zip(sub_idx, runs) if any(n in ("oob-load", "oob-store") for n in r.notes)}
    # A substituted site fed by one argument and reached once (cq-lvkq) is the plain sample with that
    # argument at the substituted value: the probe judges its domain (107: x even makes b + 2, one
    # past b, an access the C oracle cannot see when it lands in a neighbour).
    plain: Dict[int, Tuple[int, List[str]]] = {}
    for i in sub_idx:
        if i in bad:
            continue
        sm = g.samples[i]
        ci = sm["call"]
        fn = "@" + spec.calls[ci]["fn"]
        args = list(sm["args"])
        ok = True
        set_args: Set[int] = set()
        for key, v in sm["subst"].items():
            st = next((t for t in (sites or {}).get(ci, []) if t.key() == key), None)
            js = [j for (f, j) in (st.params if st else ()) if f == fn]
            if isinstance(v, list) and v:
                v = v[0]                 # reached once: reach 0 takes entry 0
            # one site per argument, or the plain input is not the substituted one (narrow review: a
            # second rotation of the same register overwrote the first site's value)
            if st is None or len(js) != 1 or not isinstance(v, str) or js[0] in set_args:
                ok = False
                break
            set_args.add(js[0])
            args[js[0]] = hexw(g.cts[ci][js[0]], int(v, 16))
        if ok:
            plain[i] = (ci, args)
    if plain:
        with tempfile.TemporaryDirectory(prefix=f"cqd-{spec.example}-s-") as tmp, \
                ProbeBuild(spec, example_dir, Path(tmp)) as pb:
            rows = {st.id: rows_for(st) for st in pb.ins.sites}
            se = Searcher(g, pb, rows, random.Random(seed + 5))
            keys = list(plain)
            # the domain test of the plain classes (drop_out_of_domain): past an object or an
            # LLVM-undefined operation; an abort or other end is in the domain (45's abort arm)
            for i, o in zip(keys, se.observe([plain[i] for i in keys])):
                if not _in_domain(o) or _ub(o, rows):
                    bad.add(i)
    if not bad:
        return
    remap, kept = {}, []
    for i, sm in enumerate(g.samples):
        if i not in bad:
            remap[i] = len(kept)
            kept.append(sm)
    g.samples = kept
    g.index = {(sm["call"], tuple(sm["args"])): j for j, sm in enumerate(kept) if "subst" not in sm}
    if hasattr(g, "sindex"):
        g.sindex = {k: remap[v] for k, v in g.sindex.items() if v in remap}

    def fix(obj):
        if isinstance(obj, dict):
            if "samples" in obj and isinstance(obj["samples"], list):
                before = len(obj["samples"])
                obj["samples"] = [remap[i] for i in obj["samples"] if i in remap]
                if len(obj["samples"]) != before:
                    obj["out_of_domain"] = obj.get("out_of_domain", 0) + before - len(obj["samples"])
            for v in obj.values():
                if isinstance(v, (dict, list)):
                    fix(v)
        elif isinstance(obj, list):
            for v in obj:
                if isinstance(v, (dict, list)):
                    fix(v)
    fix(pc)


REACH_CANDIDATES = 4096     # guided candidates per call for unreached rotation sites (cq-rzey)


def _rot_sites(run) -> Set[Tuple[str, int, str]]:
    return {(ev["fn"], ev["site"], ev["kind"]) for ev in run.events
            if ev.get("ev") == "site" and ev.get("kind") in ("theta", "phi")}


def reach_samples(g: "Gen", spec: DriverSpec, example_dir: Path, searcher: "Searcher",
                  rng: random.Random) -> Dict[int, List[int]]:
    """Per call, samples that reach a cq_theta / cq_phi site (C oracle site events) no sample so far
    reaches (cq-rzey). Candidates: classical arguments at their drivers.txt value or random in
    their domain; integer quantum arguments near one of the candidate's classical integer values
    (+-2) or small; the rest random. Kept only when in the domain (probe)."""
    from cqcheck import oracle
    o1 = sorted(example_dir.glob("*.O1.ll"))[0]
    plain = [sm for sm in g.samples if "subst" not in sm]
    reached = set()
    for r in oracle.run_samples(o1, spec, plain):
        reached |= _rot_sites(r)
    out: Dict[int, List[int]] = {}
    for ci in range(len(spec.calls)):
        qs, cs = g.quantum_slots(ci), g.classical_slots(ci)
        if not qs:
            continue
        cands = []
        for t in range(REACH_CANDIDATES):
            vals: Dict[int, int] = {}
            ints = []
            if t % 3 == 2:
                # the quantum integers first, every classical integer within +-2 of one of them
                # (compare chains like 137's x > k1 && x < k2 && ...)
                anchor = []
                for j in qs:
                    ct = g.cts[ci][j]
                    if ct.kind == "i":
                        v = rng.randint(-8, 16)
                        vals[j] = v & ((1 << ct.bits) - 1)
                        anchor.append(v)
                    else:
                        vals[j] = g.random_quantum(rng, ct)
                for j in cs:
                    ct = g.cts[ci][j]
                    if ct.kind == "i" and anchor:
                        vals[j] = (rng.choice(anchor) + rng.randint(-2, 2)) & ((1 << ct.bits) - 1)
                cands.append({"call": ci, "args": g.with_values(ci, vals)})
                continue
            for j in cs:
                ct = g.cts[ci][j]
                if ct.kind == "i" and t % 2:
                    lo, hi = g.classical_domain(ci, j)
                    v = rng.randint(lo, hi)
                    vals[j] = v & ((1 << ct.bits) - 1)
                    ints.append(v)
                elif ct.kind == "i":
                    v = int(g.base[ci][j], 16)
                    ints.append(_signed(v, ct.bits) if ct.signed else v)
            for j in qs:
                ct = g.cts[ci][j]
                if ct.kind == "i" and ints and rng.random() < 0.75:
                    v = rng.choice(ints) + rng.randint(-2, 2)
                    vals[j] = v & ((1 << ct.bits) - 1)
                else:
                    vals[j] = g.random_quantum(rng, ct)
            cands.append({"call": ci, "args": g.with_values(ci, vals)})
        new: List[dict] = []
        for c, r in zip(cands, oracle.run_samples(o1, spec, cands)):
            if r.failed:
                continue
            fresh = _rot_sites(r) - reached
            if fresh:
                new.append(c)
                reached |= fresh
        if new:
            # each with CROSS_Q other quantum values on the same classical tuple (cq-qdpd): a group
            # of one would make the reached phase "global" and leave it uncompared
            more = []
            for c in new:
                for _ in range(CROSS_Q):
                    a = list(c["args"])
                    for j in qs:
                        a[j] = hexw(g.cts[ci][j], g.random_quantum(rng, g.cts[ci][j]))
                    more.append({"call": ci, "args": a})
            new += more
            obs = searcher.observe([(c["call"], c["args"]) for c in new])
            idx = [g.add(c["call"], c["args"]) for c, o in zip(new, obs) if searcher.valid(o)]
            if idx:
                out[ci] = idx
    return out


GROUP_CROSS = 16             # cq-pdstc: a classical group's edge values are crossed up to this many combinations


def group_cover(g: "Gen", searcher: "Searcher", rng: random.Random) -> Dict[int, List[int]]:
    """cq-pdstc: per call, the samples that give every classical group (the comparison's classical key: the call and
    its classical arguments) of the set so far the quantum edge values and CROSS_Q seeded quantum values. compare.py
    identifies a measurement of ours that C does not make on a sample only from samples of the same classical
    arguments (CR rule 8, cq-1ye9c), so a group must hold quantum inputs that take a quantum arm and inputs that do
    not; a tuple a search found (totalization, trips, reach) held one sample, plus at most one substitution.
    Per group at most: the edge values crossed when their product is at most GROUP_CROSS, else each input over its
    edge values alone plus max-length diagonal rows (as the edge class), then CROSS_Q random values. Kept only when
    in the domain (probe)."""
    out: Dict[int, List[int]] = {}
    for ci in range(len(g.spec.calls)):
        qs = g.quantum_slots(ci) + g.fill_slots(ci)
        if not qs:
            continue
        quantum = [a["quantum"] for a in g.spec.calls[ci]["args"]]
        firsts: Dict[Tuple[str, ...], List[str]] = {}
        for sm in g.samples:
            if sm["call"] == ci:
                firsts.setdefault(tuple(v for v, q in zip(sm["args"], quantum) if not q), sm["args"])
        sets = [int_edges(g.slot_ctype(ci, j)) if g.slot_ctype(ci, j).kind == "i" else fp_edges(g.slot_ctype(ci, j))
                for j in qs]
        combos = _cross(sets, GROUP_CROSS)
        if not combos:
            combos = [[None] * i + [v] + [None] * (len(qs) - i - 1) for i, vs in enumerate(sets) for v in vs]
            combos += [[vs[t % len(vs)] for vs in sets] for t in range(max(len(vs) for vs in sets))]
        cands = []
        for a0 in firsts.values():
            for c in combos:
                cands.append((ci, g.set_values(ci, a0, {j: v for j, v in zip(qs, c) if v is not None})))
            for _ in range(CROSS_Q):
                cands.append((ci, g.set_values(ci, a0, {j: g.random_quantum(rng, g.slot_ctype(ci, j)) for j in qs})))
        cands = [c for c in dict.fromkeys((c, tuple(a)) for c, a in cands) if c not in g.index]
        if not cands:
            continue
        obs = searcher.observe([(c, list(a)) for c, a in cands])
        idx = [g.add(c, list(a)) for (c, a), o in zip(cands, obs) if searcher.valid(o)]
        if idx:
            out[ci] = idx
    return out


def _merge_class(cls: Dict[str, dict], extra: Dict[str, dict]) -> None:
    """Fold a call's substitution samples into its per-call class entry (edge, specials, random)."""
    for key, e in extra.items():
        cur = cls.get(key)
        if "samples" not in e:
            if cur is not None and "samples" in cur:
                cur["subst"] = e["empty"]
            else:
                cls[key] = {"empty": (cur or {}).get("empty", "") + ("; " if cur else "") +
                                     f"substituted cq_theta sites: {e['empty']}"}
            continue
        if cur is None or "samples" not in cur:
            cls[key] = dict(e)
        else:
            merged = dict(cur)
            merged["samples"] = sorted(set(cur["samples"]) | set(e["samples"]))
            merged["subst_sites"] = e["subst_sites"]
            cls[key] = merged


def drop_out_of_domain(g: Gen, pc: Dict[str, dict], searcher: "Searcher", exempt_baseline: bool = True) -> None:
    """Remove from g and from the per-call classes pc every sample outside the C program's domain:
    one that accesses outside an object (not `_in_domain`, cq-nqna) or executes an LLVM-undefined
    operation (`_ub`, cq-f075); renumber the rest. An entry that lost samples counts them in
    "out_of_domain"; one that lost all of them becomes empty with the reasons it lost them for
    (domain_reason, cq-krfj).
    `exempt_baseline=False` (cqcheck user, whose baseline is made up, not drivers.txt data: cq-sujz)
    filters the baseline calls like every other sample."""
    if getattr(g, "sindex", None):
        D.unimplemented("drop_out_of_domain after cq_theta substitution samples were added")
    obs = searcher.observe([(s["call"], s["args"]) for s in g.samples])
    # the drivers.txt calls are spec input data and stay samples 0 .. ncalls-1 even when one of
    # them leaves an object (91 stores a[0] into malloc(0), 107 reads one past b: cq-b4re)
    why: Dict[int, str] = {}
    for i, o in enumerate(obs):
        if i < len(g.spec.calls) and exempt_baseline:
            continue
        r = domain_reason(o, searcher.rows_by_site)
        if r:
            why[i] = r
    bad = set(why)
    if not bad:
        return
    remap: Dict[int, int] = {}
    kept = []
    for i, s in enumerate(g.samples):
        if i not in bad:
            remap[i] = len(kept)
            kept.append(s)
    g.samples = kept
    g.index = {(s["call"], tuple(s["args"])): j for j, s in enumerate(kept)}
    for cls in pc.values():
        for key, e in list(cls.items()):
            if "samples" not in e:
                continue
            new = [remap[i] for i in e["samples"] if i in remap]
            n = len(e["samples"]) - len(new)
            if not n:
                e["samples"] = new
            elif new:
                e["samples"] = new
                e["out_of_domain"] = n
            else:
                counts = Counter(why[i] for i in e["samples"] if i in why)
                parts = [f"{k} {r}" for r, k in sorted(counts.items())]
                cls[key] = {"empty": f"every one of its {n} samples is outside the C program's domain: "
                                     f"{', '.join(parts)}", "out_of_domain": n}


def classical_candidates(g: Gen, rng: random.Random) -> Dict[int, List[List[str]]]:
    out = {}
    for ci in range(len(g.spec.calls)):
        cs = g.classical_slots(ci)
        qs = g.quantum_slots(ci)
        cands = []
        if cs:
            for t in range(n_random_classical() * 2):
                vals = {j: g.random_classical(rng, ci, j) for j in cs}
                if t % 2 and qs:
                    vals.update({j: g.random_quantum(rng, g.cts[ci][j]) for j in qs})
                cands.append(g.with_values(ci, vals))
        out[ci] = cands
    return out


OOB_REASON = "access outside an object (cq-nqna)"
UB_REASON = "execute an LLVM-undefined operation (cq-f075)"


def domain_reason(o: Obs, rows_by_site: Dict[int, List[Row]]) -> Optional[str]:
    """Why a probed sample is outside the C program's domain (OOB_REASON or UB_REASON), or None."""
    if not _in_domain(o):
        return OOB_REASON
    if _ub(o, rows_by_site):
        return UB_REASON
    return None


def _in_domain(o: Obs) -> bool:
    """No access outside an object, or the C program as the oracle runs it (cut at K) stops before
    it (cq-b19i): undefined in C otherwise (cq-q9hd, cq-nqna)."""
    return not o.oob or o.cap_ok


# cq-yd85w: the noreturn calls that end the program (CR rule 16), 1 abort, 0 exit with its status
_ENDS = {"@abort": 1, "@llvm.trap": 1, "@__assert_fail": 1, "@__assert_rtn": 1, "@_exit": 0, "@_Exit": 0}


def _valid(o: Obs, rows_by_site: Dict[int, List[Row]]) -> bool:
    if o.oob:
        return o.cap_ok and not _ub(o, rows_by_site)
    # an LLVM-undefined operation (a trapping division included) is outside the domain (CLAUDE.md
    # Domain, cq-f075); an abort or exit is not undefined and is in it (cq-yd85w, DECISIONS cq-tdqrq)
    return o.ended and not _ub(o, rows_by_site)


def _cap_clean(r) -> bool:
    """An oracle SampleRun that stopped at the K cutoff without touching memory outside an object."""
    return (not r.failed and r.outcome.startswith("cap:")
            and not any(n in ("oob-load", "oob-store") for n in r.notes))


def confirm_cap(pb: "ProbeBuild", keys: Sequence[Tuple[int, Tuple[str, ...]]], obs: Sequence[Obs]) -> None:
    """Set Obs.cap_ok from the C oracle's runs of these samples (cq-b19i)."""
    from cqcheck import oracle
    o1 = sorted(pb.example_dir.glob("*.O1.ll"))[0]
    # The oracle's step budget comes from the probe (cq-u9al, cq-ir5z): the probe stopped the sample
    # at its first access outside an object after o.hdrs header executions, and the oracle runs the
    # same path up to its cut (both count every natural-loop header execution of the sample, the
    # setup's excluded), so a cut before that access comes within o.hdrs. The budget is twice that,
    # rounded up to a power of two (at least 1024, at most HDR_CAP), and the samples run in one oracle
    # batch per budget. A run past its budget is not cap-clean: a smaller budget can only drop a
    # sample, never admit one, and a failing sample costs about its own probe run.
    groups: Dict[int, List[int]] = {}
    for k, o in enumerate(obs):
        cap = 1024
        while cap < 2 * (o.hdrs + 1) and cap < hdr_cap():
            cap *= 2
        groups.setdefault(min(cap, hdr_cap()), []).append(k)
    for cap, ks in sorted(groups.items()):
        runs = oracle.run_samples(o1, pb.spec, [{"call": keys[k][0], "args": list(keys[k][1])} for k in ks],
                                  tripcap=cap)
        for k, r in zip(ks, runs):
            obs[k].cap_ok = _cap_clean(r)


class Searcher:
    """Mutation search over the scalar arguments of one call, guided by a distance to the target."""

    def __init__(self, g: Gen, pb: ProbeBuild, rows_by_site, rng: random.Random):
        self.g, self.pb, self.rows_by_site, self.rng = g, pb, rows_by_site, rng
        self.cache: Dict[Tuple[int, Tuple[str, ...]], Obs] = {}
        self.runs = 0
        self.oracle_runs = 0
        # cq-hfj9: every cached candidate's validity, settled once observe() has its cap_ok; the valid
        # ones in observation order; and, per record kind ("p" and "m" by site, "t" by loop) and id,
        # the valid candidates whose observation has records there (Searcher.search's `support`)
        self._valid: Dict[Tuple[int, Tuple[str, ...]], bool] = {}
        self.valid_keys: List[Tuple[int, Tuple[str, ...]]] = []
        self._with: Dict[Tuple[str, int], List[Tuple[int, Tuple[str, ...]]]] = {}

    def valid(self, o: Obs) -> bool:
        return _valid(o, self.rows_by_site)

    def observe(self, cands: List[Tuple[int, List[str]]]) -> List[Obs]:
        todo = [(c, a) for c, a in cands if (c, tuple(a)) not in self.cache]
        uniq = list(dict.fromkeys((c, tuple(a)) for c, a in todo))
        if uniq:
            obs = self.pb.run([{"call": c, "args": list(a)} for c, a in uniq])
            self.runs += len(uniq)
            for k, o in zip(uniq, obs):
                self.cache[k] = o
            flagged = [k for k, o in zip(uniq, obs) if o.oob]
            if flagged:
                self.oracle_runs += len(flagged)
                confirm_cap(self.pb, flagged, [self.cache[k] for k in flagged])
            for k, o in zip(uniq, obs):
                v = self._valid[k] = _valid(o, self.rows_by_site)
                if v:
                    self.valid_keys.append(k)
                    for kind, recs in (("p", o.p), ("m", o.m), ("t", o.t)):
                        for i in recs:
                            self._with.setdefault((kind, i), []).append(k)
        return [self.cache[(c, tuple(a))] for c, a in cands]

    def key_valid(self, k: Tuple[int, Tuple[str, ...]]) -> bool:
        """valid() of a cached candidate."""
        return self._valid[k]

    def interesting(self, call: int, j: int) -> List[int]:
        ct = self.g.cts[call][j]
        w = ct.bits
        m = (1 << ct.storage_bits) - 1
        if ct.kind == "i":
            vals = set(int_edges(ct)) | {k & m for k in range(-2, 2 * 64 + 3)}
            vals |= {(1 << e) & m for e in range(w)} | {((1 << e) + 1) & m for e in range(w)}
            if not self.g.spec.calls[call]["args"][j]["quantum"]:
                lo, hi = self.search_domain(call, j)
                vals = {v for v in vals if lo <= (_signed(v, w) if ct.signed and w > 1 else v) <= hi}
            return sorted(vals)
        vals = fp_edges(ct) + fp_specials(ct)
        for x in (0.5, 2.0, 3.0, 1e10, -1e10, 2.0 ** 31, 2.0 ** 32, 2.0 ** 63, 2.0 ** 64, -2.0 ** 31 - 1, 300.0):
            vals.append({32: f32_bits, 64: f64_bits, 80: f80_from_float}[w](x))
        if w == 80:
            vals += f80_noncanonical()
        return vals

    def search_domain(self, call: int, j: int) -> Tuple[int, int]:
        """A search may give a classical integer any value of its type (the validity check drops a
        candidate the C program cannot run), except in a call that passes a driver object, where
        the classical domain keeps the call inside the object."""
        g = self.g
        ct = g.cts[call][j]
        if g.has_driver_object(call) or ct.bits == 1:
            return g.classical_domain(call, j)
        if ct.signed:
            return -(1 << (ct.bits - 1)), (1 << (ct.bits - 1)) - 1
        return 0, (1 << ct.bits) - 1

    def mutate(self, call: int, args: List[str]) -> List[str]:
        g = self.g
        slots = g.quantum_slots(call) + g.classical_slots(call)
        a = list(args)
        for _ in range(self.rng.choice((1, 1, 2))):
            j = self.rng.choice(slots)
            ct = g.cts[call][j]
            cur = int(a[j], 16)
            r = self.rng.random()
            if r < 0.2:
                v = self.rng.choice(self.interesting(call, j))
            elif r < 0.4:
                core = int_edges(ct) if ct.kind == "i" else fp_edges(ct) + fp_specials(ct)
                if ct.kind == "i" and not g.spec.calls[call]["args"][j]["quantum"]:
                    lo, hi = self.search_domain(call, j)
                    core = [x for x in core if lo <= (_signed(x, ct.bits) if ct.signed and ct.bits > 1 else x) <= hi] or [cur]
                v = self.rng.choice(core)
            elif ct.kind == "i" and r < 0.8:
                d = self.rng.choice((1, -1)) * self.rng.choice((1, 1, 2, 3, 5, 8, 16, 100, 1 << 10, 1 << 20))
                v = cur + d
                if not g.spec.calls[call]["args"][j]["quantum"]:
                    lo, hi = self.search_domain(call, j)
                    sv = _signed(v, ct.bits) if ct.signed and ct.bits > 1 else v & ((1 << ct.bits) - 1)
                    v = min(max(sv, lo), hi)
            elif g.spec.calls[call]["args"][j]["quantum"]:
                v = g.random_quantum(self.rng, ct)
            elif ct.kind == "i":
                lo, hi = self.search_domain(call, j)
                v = self.rng.randint(lo, hi) if self.rng.random() < 0.3 else g.random_classical(self.rng, call, j)
            else:
                v = g.random_classical(self.rng, call, j)
            a[j] = hexw(ct, v)
        return a

    def search(self, pool: List[Tuple[int, List[str]]], dist: Callable[[Obs], float],
               budget: int = 0, support: Optional[Tuple[str, int, float]] = None) -> Optional[Tuple[int, List[str]]]:
        """The first candidate with distance 0, or None after the budget (default search_budget()).

        Each round mutates the elite: the 8 candidates of least distance, ties at the cut broken
        uniformly at random. cq-hfj9: the candidates are kept grouped by distance, so a round draws its
        elite from the lowest groups instead of shuffling and sorting every candidate seen so far (the
        same choice in distribution; that shuffle and sort were most of a search's time on musl's
        erff, whose distances are mostly ties). `support` (kind, id, default): `dist` reads only the
        observation's records of that kind ("p" or "m" at a site, "t" at a loop) and is `default` on
        one with none there, so only the candidates with records there are measured; the others form
        the `default` group as they are."""
        budget = budget or search_budget()
        self.observe(pool)
        groups: Dict[float, List[Tuple[int, Tuple[str, ...]]]] = {}

        def put(d, k):
            grp = groups.get(d)
            if grp is None:
                groups[d] = [k]
            else:
                grp.append(k)
        # every candidate observed so far (the pool and earlier searches) is a starting point
        if support is None:
            measured = self.valid_keys
        else:
            measured = self._with.get(support[:2], [])
            if len(measured) < len(self.valid_keys):
                ms = set(measured)
                rest = [k for k in self.valid_keys if k not in ms]
                if rest:
                    groups[support[2]] = rest
        for k in measured:
            d = dist(self.cache[k])
            if d == 0:
                return k[0], list(k[1])
            put(d, k)
        if not groups:
            return None
        ds = sorted(groups)
        spent = 0
        while spent < budget:
            elite: List[Tuple[int, Tuple[str, ...]]] = []
            for d in ds:
                grp = groups[d]
                need = 8 - len(elite)
                elite += grp if len(grp) <= need else self.rng.sample(grp, need)
                if len(elite) == 8:
                    break
            batch = []
            for _ in range(SEARCH_BATCH):
                c, a = self.rng.choice(elite)
                if not (self.g.quantum_slots(c) or self.g.classical_slots(c)):
                    continue
                batch.append((c, self.mutate(c, a)))
            if not batch:
                return None
            spent += len(batch)
            for (c, a), o in zip(batch, self.observe(batch)):
                if not self._valid[(c, tuple(a))]:
                    continue
                d = dist(o)
                if d == 0:
                    return c, a
                if d not in groups:
                    bisect.insort(ds, d)
                put(d, (c, tuple(a)))
        return None


# ------------------------------------------------------------------------------------------------
# The SampleSet
# ------------------------------------------------------------------------------------------------

def _cache_dir() -> Path:
    return Path(os.environ.get("CQ_SAMPLES_CACHE", D.REPO / "build" / "chk-drivers"))


# Light mode (owner 2026-11-03, the libc sweep): the edge, fp-special, exhaustive and seeded samples only; no
# probe-build search (no totalization rows, no loop-trip inputs). A smoke check that catches wrong scripts, never
# the blocker itself. Set by cqcheck user --light.
LIGHT = False
# Targeted inputs (cqcheck user --args: a test's case its light sampling does not reach): each (values, subst): values
# (bit patterns as ints) for the classical scalar arguments of a call, in order, kept as the seeded classical set is
# (inside the C program's domain); subst {site key: [value per reach]}, when given, also the sample with those cq_theta
# substitutions on those arguments, domain-filtered like every substitution sample.
EXTRA_ARGS: List[Tuple[List[int], Dict[str, List[int]]]] = []


def _cache_key(spec: DriverSpec, example_dir: Path, exempt_baseline: bool = True) -> str:
    h = hashlib.sha256()
    if LIGHT:
        h.update(b"light\n")
    if EXTRA_ARGS:
        h.update(f"args {EXTRA_ARGS}\n".encode())
    if not exempt_baseline:
        h.update(b"baseline-filtered\n")      # cqcheck user (cq-sujz); the corpus key adds nothing
    h.update(b"full\n" if full_mode() else b"quick\n" if quick_mode() else b"default\n")   # the mode
    h.update(json.dumps([spec.example, spec.protos, spec.setup, spec.calls], sort_keys=True).encode())
    from cqcheck import oracle as _oracle
    for p in sorted(Path(example_dir).glob("*.O1.ll")):
        h.update(p.read_bytes())
        # the injection bundle files the C oracle links into it (cq-sl4s); nothing when none is linked
        bundle = _oracle.bundle_for(p.read_text()) or _oracle.entries_bundle(p.read_text())
        if bundle:
            h.update(_oracle.bundle_key(bundle).encode())
    # the drivers.txt line (its argument values are the baselines, samples 0 .. ncalls-1) and the C
    # oracle, which the trip, cap and reach searches run (cq-f3mz)
    line = D.read_drivers_txt(Path(example_dir).resolve().parent.parent / "_tools" / "drivers.txt").get(spec.example)
    h.update(repr(line).encode())
    for f in (Path(__file__), Path(D.__file__)):
        h.update(f.read_bytes())
    # the oracle's key covers oracle.py, its runtime and instrumentation and the pass sources it
    # compiles in (taint, the loop classifier): all decide trips, caps and reached sites (narrow review)
    h.update(_oracle.SRC_KEY.encode())
    # the cost budget and the witness search's limits (cq-g8md): they decide samples and uncovered targets
    h.update(f"budget {cost_budget()} {hdr_cap()} no-past-budget\n".encode())
    return h.hexdigest()[:20]


def cached(spec: DriverSpec, example_dir: Path, exempt_baseline: bool = True) -> bool:
    """Whether sample_set finds the set in its cache."""
    return (_cache_dir() / f"{spec.example}.{_cache_key(spec, Path(example_dir), exempt_baseline)}.json").exists()


def sample_set(spec: DriverSpec, example_dir: Path, exempt_baseline: bool = True) -> SampleSet:
    """The SampleSet of one example (cq-zew). Deterministic; cached under build/chk-drivers/.
    `exempt_baseline` (default, the corpus): the drivers.txt calls are spec input data and stay
    samples 0 .. ncalls-1 whatever their domain; False (cqcheck user's made-up baseline, cq-sujz):
    they are domain-filtered like every other sample."""
    example_dir = Path(example_dir)
    key = _cache_key(spec, example_dir, exempt_baseline)
    cache = _cache_dir() / f"{spec.example}.{key}.json"
    if cache.exists():
        from cqcheck import cachegc
        cachegc.used(cache)
        d = json.loads(cache.read_text())
        return SampleSet(**d)
    ss = build_sample_set(spec, example_dir, exempt_baseline)
    cache.parent.mkdir(parents=True, exist_ok=True)
    tmp = cache.with_suffix(f".tmp{os.getpid()}")
    tmp.write_text(json.dumps({"example": ss.example, "samples": ss.samples, "classes": ss.classes},
                              sort_keys=True))
    tmp.replace(cache)
    return ss


def build_sample_set(spec: DriverSpec, example_dir: Path, exempt_baseline: bool = True) -> SampleSet:
    example_dir = Path(example_dir)
    line = D.read_drivers_txt(example_dir.resolve().parent.parent / "_tools" / "drivers.txt")[spec.example]
    baselines = D.baseline_values(line, spec)
    g = Gen(spec, baselines)
    for ci in range(len(spec.calls)):
        g.add(ci, baselines[ci])          # samples 0 .. ncalls-1 are the drivers.txt calls
    seed = _example_seed(spec.example)
    rng = random.Random(seed)
    pc = per_call_classes(g, rng)

    with tempfile.TemporaryDirectory(prefix=f"cqd-{spec.example}-") as tmp, \
            ProbeBuild(spec, example_dir, Path(tmp)) as pb:
        sites = pb.ins.sites
        rows_by_site: Dict[int, List[Row]] = {s.id: rows_for(s) for s in sites}
        searcher = Searcher(g, pb, rows_by_site, random.Random(seed + 1))
        drop_out_of_domain(g, pc, searcher, exempt_baseline)

        # the classical seeded set: kept when the C program runs to completion on it
        cc = classical_candidates(g, rng)
        rc = {}
        for ci in range(len(spec.calls)):
            cs = g.classical_slots(ci)
            if not cs:
                rc[str(ci)] = {"empty": "no classical scalar argument in this call"}
                continue
            cands = [(ci, a) for a in cc[ci]]
            obs = searcher.observe(cands)
            kept = [g.add(c, a) for (c, a), o in zip(cands, obs) if searcher.valid(o)][:n_random_classical()]
            if EXTRA_ARGS:
                xa = [(ci, g.with_values(ci, dict(zip(cs, vals)))) for vals, _ in EXTRA_ARGS]
                kept += [g.add(c, a) for (c, a), o in zip(xa, searcher.observe(xa)) if searcher.valid(o)]
            # cq-qdpd: each kept classical tuple with CROSS_Q further quantum values, so a group (one
            # classical tuple) holds several quantum inputs and a phase is "global" only when it
            # really is constant over them (a group of one makes every phase global)
            qs = g.quantum_slots(ci) + g.fill_slots(ci)      # the elements of a fill too
            if kept and qs:
                xc = []
                for k in list(kept):
                    a0 = g.samples[k]["args"]
                    for _ in range(CROSS_Q):
                        a = g.set_values(ci, a0, {j: g.random_quantum(rng, g.slot_ctype(ci, j)) for j in qs})
                        xc.append((ci, a))
                xobs = searcher.observe(xc)
                kept += [g.add(c, a) for (c, a), o in zip(xc, xobs) if searcher.valid(o)]
            if kept:
                rc[str(ci)] = {"samples": kept}
            else:
                rc[str(ci)] = {"empty": f"none of {len(cands)} seeded classical candidates ran to completion "
                                        f"in the C program (outcomes: "
                                        f"{sorted(set(o.end for o in obs))})"}

        # the pool every search starts from: all samples so far (capped, deterministic)
        pool_idx = list(range(len(g.samples)))
        if len(pool_idx) > 2000:
            pool_idx = pool_idx[:len(spec.calls)] + random.Random(seed + 2).sample(pool_idx[len(spec.calls):], 2000)
        pool = [(g.samples[i]["call"], g.samples[i]["args"]) for i in pool_idx]
        pool_obs = searcher.observe(pool)
        reached_sites: Set[int] = set()
        for o in pool_obs:
            reached_sites |= set(o.p) | set(o.m)

        # totalization rows (skipped in light mode)
        tot_rows = []
        for s in (sites if not LIGHT else []):
            for row in rows_by_site[s.id]:
                entry = {"site": s.key(), "row": row.row}
                sr = static_reason(row)
                if ub_row(row):
                    entry["empty"] = ("outside the domain: undefined in LLVM (owner ruling 2026-10-28, "
                                      "CLAUDE.md Domain; cq-f075)")
                    tot_rows.append(entry)
                    continue
                if sr:
                    entry["empty"] = f"cannot be hit: {sr}"
                    tot_rows.append(entry)
                    continue
                hits = [g.index[(c, tuple(a))] for (c, a), o in zip(pool, pool_obs)
                        if any(row.hit(r) for r in _records(o, s)) and (c, tuple(a)) in g.index]
                if not hits:
                    def dist(o, s=s, row=row):
                        recs = _records(o, s)
                        return min((row.dist(r) for r in recs), default=1e308)
                    found = searcher.search(pool, dist, support=("m" if s.kind == "mem" else "p", s.id, 1e308))
                    if found:
                        hits = [g.add(*found)]
                if hits:
                    entry["samples"] = sorted(set(hits))[:16]
                else:
                    seen_vals = sorted({row.dist(r) for o in pool_obs for r in _records(o, s)})[:3]
                    entry["empty"] = (f"unreachable by search: the site ran in "
                                      f"{sum(1 for o in pool_obs if _records(o, s))} of {len(pool)} pool samples"
                                      + (f", closest distances {seen_vals}" if seen_vals else
                                         " (the drivers never reach it)")
                                      + f"; {searcher.runs} probe runs in total")
                tot_rows.append(entry)
        totalization = {"rows": tot_rows} if tot_rows else {
            "rows": [], "empty": "light mode: no totalization search" if LIGHT else
            "no instruction of the example is named by a CR §2 row"}

        # trips
        bounded = [str(ci) for ci in range(len(spec.calls)) if g.has_driver_object(ci) and g.classical_slots(ci)]
        bound_note = (f"; in calls {', '.join(bounded)} (which pass a driver object) an integer classical "
                      f"argument ranges over [0, its drivers.txt value]") if bounded else ""
        loops_out = [] if LIGHT else trip_classes(spec, example_dir, g, pb, searcher, pool,
                                                  bound_note)
        trips_cls = {"K": K, "loops": loops_out}
        if not loops_out:
            trips_cls["empty"] = "light mode: no trip search" if LIGHT else "the example has no loop"

        # cq-rzey: reach every cq_theta / cq_phi site some input reaches. A site no sample reaches is
        # never compared (137's nine-leaf condition: no random sample satisfies all nine compares).
        # Guided candidates, per call: quantum integers near the call's classical argument values.
        reach_extra = reach_samples(g, spec, example_dir, searcher, random.Random(seed + 4))
        for ci, idx in reach_extra.items():
            e = pc["edge"].get(str(ci))
            if e is not None and "samples" in e:
                e["samples"] = sorted(set(e["samples"]) | set(idx))
                e["reach"] = len(idx)
            elif idx:
                pc["edge"][str(ci)] = {"samples": sorted(set(idx)), "reach": len(idx)}

        # cq-pdstc: every classical group carries the quantum edge set and CROSS_Q seeded quantum values
        group_extra = group_cover(g, searcher, random.Random(seed + 5))
        for ci, idx in group_extra.items():
            e = pc["edge"].get(str(ci))
            if e is not None and "samples" in e:
                e["samples"] = sorted(set(e["samples"]) | set(idx))
                e["group_cover"] = len(idx)
            elif idx:
                pc["edge"][str(ci)] = {"samples": sorted(set(idx)), "group_cover": len(idx)}

    # cq_theta substitution (cq-6m2): appended after every search, which reads samples by (call, args)
    mod = D.read_module(sorted(example_dir.glob("*.O1.ll"))[0])
    sites = {ci: D.substituted_sites(mod, spec, ci) for ci in range(len(spec.calls))}
    reaches, reach_bases = theta_reaches(spec, example_dir, sites, g) if any(sites.values()) else ({}, {})
    # cq-15cu: a cq_theta site no sample reaches is never substituted; it is reported, not skipped
    unreached = {ci: [st.key() for st in sts if not reaches.get(ci, {}).get(st.key())]
                 for ci, sts in sites.items()}
    # A site fed by a varied argument (cq-lvkq) is substituted only where its reach index means the
    # same on both sides: reached once, in a module with no cq_invert region. In a loop the lowered
    # side reaches it on every unrolled trip and the C program only on taken ones; an inverted
    # region runs its reaches in reverse (61, 126, 130). Orchestrator decision, owner may override.
    # cq-mopw: so does a site any cq_invert region may reach, whatever feeds it: the C program runs
    # the region forward and the circuit its adjoint (CR rule 17), so two reaches of a region on one
    # register leave the C program the later one's value and the circuit the earlier one's (61's
    # invert_call, every argument classical under cqcheck user).
    inverted = any(n.startswith("@__cq_invert") or n.startswith("@cq_invert")
                   for n in list(mod.declares) + list(mod.functions))
    in_region = inverted_region_sites(mod) if inverted else set()
    for ci in list(sites):
        varied = varied_params(spec, ci)
        sites[ci] = [st for st in sites[ci]
                     if st.key() not in in_region
                     and (not (st.params & varied) or (not inverted and reaches.get(ci, {}).get(st.key(), 0) == 1))]
    if any(sites.values()):
        sc = subst_classes(g, random.Random(seed + 3), sites, reaches, reach_bases)
        _merge_class(pc["edge"], sc["edge"])
        _merge_class(pc["specials"], sc["specials"])
        _merge_class(pc["rq"], sc["rq"])
        for key, e in sc["exhaustive"].items():
            cur = pc["exhaustive"].get(key, {})
            if "samples" in e:
                # it crosses the argument values with the reaches: it supersedes the argument-only set
                pc["exhaustive"][key] = e
            elif "samples" in cur and cur.get("bits", 0) == 0:
                pc["exhaustive"][key] = {"empty": e["empty"]}    # the drivers.txt call alone is not exhaustive
            elif "samples" in cur:
                cur["subst"] = e["empty"]
            else:
                pc["exhaustive"][key] = {"empty": cur.get("empty", "") + "; " + e["empty"]}
    for ci, names in unreached.items():
        if names:
            pc["edge"].setdefault(str(ci), {"empty": "no edge sample"})["unreached_sites"] = names

    for vals, sub in EXTRA_ARGS:
        for ci, sts in sites.items():
            by_key = {st.key(): st for st in sts}
            s = {k: [_site_hex(by_key[k], v) for v in vs] if len(vs) > 1 else _site_hex(by_key[k], vs[0])
                 for k, vs in sub.items() if k in by_key}
            if s:
                i = g.add_subst(ci, g.with_values(ci, dict(zip(g.classical_slots(ci), vals))), s)
                e = pc["edge"].setdefault(str(ci), {})
                e.pop("empty", None)
                e.setdefault("samples", []).append(i)
                e["targeted"] = e.get("targeted", 0) + 1

    if getattr(g, "sindex", None):
        drop_subst_out_of_domain(g, pc, spec, example_dir, sites, seed)

    classes = {
        "edge": pc["edge"],
        "specials": pc["specials"],
        "exhaustive": pc["exhaustive"],
        "random_seed": {"seed": seed, "quantum": pc["rq"], "classical": rc},
        "totalization": totalization,
        "trips": trips_cls,
    }
    return SampleSet(example=spec.example, samples=g.samples, classes=classes)


def trip_hit(events: Sequence[dict], loops: Sequence[dict], loop: str, t: int) -> bool:
    """The C oracle ran loop `loop` for `t` trips in one sample: a T1 trip event with n == t, or, for
    a quantum-exit loop the oracle cut at K (cq-8ay), a T2 record {loop, capped: true, n: K} for any
    t > K. A capped activation never takes an exit edge, so it has no trip event (cq-ldo7)."""
    if any(e.get("ev") == "trip" and e.get("loop") == loop and int(e["n"]) == t for e in events):
        return True
    return any(r.get("loop") == loop and r.get("capped") is True and t > int(r["n"]) for r in loops)


def trip_classes(spec, example_dir, g, pb, searcher, pool, bound_note) -> List[dict]:
    """Per loop and per target trip count, a sample on which the C oracle's trip counter reports that
    count. The probe build's header counters drive the search; candidates within one trip of a target
    (the probe counts header executions, the oracle trips begun, and a skipped guard as 0) go to the
    C oracle, which decides. For K+1, candidates the probe sees running longer go too: the oracle
    cuts a quantum-exit loop at K and reports that as a capped record (trip_hit)."""
    from cqcheck import oracle
    loops = pb.ins.loops
    if not loops:
        return []
    oid = {lp.id: lp.key() for lp in loops}
    targets = (0, K - 1, K, K + 1)
    cands: List[Tuple[int, Tuple[str, ...]]] = []

    searcher.observe(pool)

    def with_count(lp: Loop, pred) -> List[Tuple[int, Tuple[str, ...]]]:
        ks = [k for k, o in searcher.cache.items() if searcher.key_valid(k) and pred(o.t.get(lp.id, []))]
        ks.sort(key=lambda k: (k not in g.index, g.index.get(k, 0)))
        return ks

    for lp in loops:
        for t in targets:
            # the oracle's t is the probe's t, or t + 1 for an exit from a header that is not a latch:
            # search for each count the cache lacks (a count one off does not stand in for it, cq-ldo7)
            for u in (t, t + 1):
                if not with_count(lp, lambda ns, u=u: u in ns):
                    def dist(o, lp=lp, u=u):
                        return min((abs(n - u) for n in o.t.get(lp.id, [])), default=1e308)
                    found = searcher.search(pool, dist, support=("t", lp.id, 1e308))
                    if found:
                        cands.append((found[0], tuple(found[1])))
            # up to 8 candidates per probe count near t
            for v in (t, t + 1, t - 1):
                cands += with_count(lp, lambda ns, v=v: v in ns)[:8]
            if t == 0:
                cands += with_count(lp, lambda ns: not ns)[:8]
            if t == K + 1:
                # the oracle cuts a quantum-exit loop at K: a longer probe run is a K+1 candidate
                cands += with_count(lp, lambda ns: any(n > t + 1 for n in ns))[:8]
    # the drivers.txt calls first, those still samples: cqcheck user's made-up baseline is domain-filtered
    # (exempt_baseline=False, cq-sujz) and may be gone, so g.samples[ci] is no baseline there (cq-0jq1)
    base = [(ci, tuple(g.base[ci])) for ci in range(len(spec.calls)) if (ci, tuple(g.base[ci])) in g.index]
    cands = list(dict.fromkeys(base + [(c, tuple(a)) for c, a in cands]))
    o1 = sorted(Path(example_dir).glob("*.O1.ll"))[0]
    runs = oracle.run_samples(o1, spec, [{"call": c, "args": list(a)} for c, a in cands])
    seen: Dict[str, Set[int]] = {}
    capped: Dict[str, Set[int]] = {}
    for (c, a), r in zip(cands, runs):
        if r.failed:
            continue
        for e in r.events:
            if e.get("ev") == "trip":
                seen.setdefault(e["loop"], set()).add(int(e["n"]))
        for rec in r.loops:
            if rec.get("capped") is True:
                capped.setdefault(rec["loop"], set()).add(int(rec["n"]))
    known = set(oid.values())
    stray = sorted((set(seen) | {l for l in capped if not l.endswith(":recursion")}) - known)
    if stray:
        D.unimplemented(f"{spec.example}: the C oracle reports loops {stray} the probe build does not know "
                        f"(probe loops {sorted(known)})")
    out = []
    for lp in loops:
        trips = {}
        for t in targets:
            hit = None
            for (c, a), r in zip(cands, runs):
                if not r.failed and trip_hit(r.events, r.loops, oid[lp.id], t):
                    hit = g.add(c, list(a))
                    break
            if hit is not None:
                trips[str(t)] = {"sample": hit}
                continue
            obs_c = sorted(seen.get(oid[lp.id], set()))
            cap_c = sorted(capped.get(oid[lp.id], set()))
            if not obs_c and not cap_c and not any(lp.id in o.t for o in searcher.cache.values()):
                why = "the loop is never reached from the drivers.txt calls"
            else:
                why = (f"no input found: the C oracle's trip counts on {len(cands)} candidates are "
                       f"{obs_c[:12]}{' ...' if len(obs_c) > 12 else ''}"
                       + (f", and it cut the loop at K = {cap_c}" if cap_c else "")
                       + (" (it reports 0 only when a guard branch skips the loop)" if t == 0 else "")
                       + f"; {searcher.runs} probe runs searched")
            trips[str(t)] = {"empty": why + bound_note}
        from cqcheck import gaps
        out.append({"loop": lp.key(),
                    "parent": (loops[lp.parent].key() if lp.parent is not None else None), "trips": trips,
                    "zero": gaps.zero_meaning(pb.mod.functions[lp.fn], lp.header, lp.blocks)})
    if any("empty" in e for o in out for e in o["trips"].values()):
        construct_trip_targets(spec, example_dir, g, searcher, out)
    return out


# ------------------------------------------------------------------------------------------------
# Constructed trip inputs and the domain proof (cq-oou2)
# ------------------------------------------------------------------------------------------------
#
# Orchestrator decision (cq-oou2, under CLAUDE.md Domain "whatever LLVM does, we do"; owner may
# override): a trip target the search left empty is impossible in the domain when the inputs that
# would reach it are undefined as LLVM defines it. The checker shows this per target by constructing
# inputs (each integer argument of each drivers.txt call, one at a time, raised or set to the
# values below, the rest at the drivers.txt values) and running them in the C oracle, which keeps
# running past an access outside an object (loads read 0, stores are dropped) and notes it, so its
# trip counters show the count such an input would reach. For each target:
#
#   found       a constructed input reaches it inside the domain (the probe's validity and the
#               oracle's clean run): it is the target's sample (a search miss, fixed);
#   IMPOSSIBLE  at least one constructed input reaches it, and every one that does is outside the
#               domain (an access past an object, an LLVM-undefined §2 row, a "ub" or "crash" note of
#               the oracle), and the cost budget stopped no constructed input (cq-hsan, CR §6 of
#               CQ_spec afef520: an exhausted budget proves nothing; a run the budget cut may reach
#               the target cleanly later). With a stopped input there is no proof here: the target
#               is uncovered (uncovered_targets), unless a static proof (gaps.loop_facts) excludes it;
#   IMPOSSIBLE  (exhaustion) no input of any drivers.txt call reaches it, every input enumerated: each
#               call's inputs are integer quantum scalars of at most EXHAUST_BITS bits in all and
#               floating-point classical arguments the function uses only as cq_theta / cq_phi angles
#               (the identity in the C oracle), every cq_theta rotates such a parameter itself in the
#               entry block (so the values after it are enumerated too), and every enumerated run
#               returns, inside the domain;
#   MISSING     otherwise: no constructed input reaches it, or one does on a run neither clean nor
#               undefined (past its step budget, failed). A count reached only with the K cutoff off
#               (68's outer loop: x >= 5 runs the inner loop past K first) is MISSING too: that the
#               constructed inputs end at another loop's cutoff first is evidence, not a proof
#               (orchestrator decision on cq-oou2 under cq-h4pn's, owner may override).
#
# Search evidence alone never proves impossibility: the proof needs a witness that reaches the count.
#
# Trip counting (cq-97oj (4)): a constructed input reaches a count when its run cut at K or its run
# with the cutoff off (every function's K flag at TRIP_UNCUT_K) reports it; its domain is its cut run's.
#
# Cost (cq-oou2, cq-g8md): the constructed runs are the oracle cut at K within the cost budget
# (cost_budget(), owner ruling 2026-11-01) in its trip mode. A target is at most K + 1 trips of one
# activation, so a run past the budget (a classical loop over a large bound, 58's n near 2^31) shows
# only what it reached before it; it is no witness of a clean reach, but an undefined access it noted
# before the budget still is one (the oracle notes it when it happens), and only when the budget
# stopped no constructed input. A target still empty after them while the budget stopped some input
# is uncovered (uncovered_targets); nothing runs past the budget (owner 2026-11-01).


def trip_construct_values(ct: D.CType, base: int) -> List[int]:
    """The values an integer argument takes in the constructed trip inputs (bit patterns at ct.bits):
    the edges, the drivers.txt value and K + 2 above it, the targets and their neighbours, and every
    power of two with its neighbours."""
    w = ct.bits
    m = (1 << w) - 1
    b = _signed(base, w) if ct.signed else base & m
    vals = set(int_edges(ct))
    vals |= {(b + d) & m for d in range(-1, K + 3)}
    vals |= {v & m for t in (0, K - 1, K, K + 1) for v in (t - 1, t, t + 1)}
    for e in range(w):
        vals |= {((1 << e) + d) & m for d in (-1, 0, 1)}
    return sorted(vals)


def trip_constructed_inputs(g: "Gen") -> List[Tuple[int, Tuple[str, ...]]]:
    out: List[Tuple[int, Tuple[str, ...]]] = []
    for ci in range(len(g.spec.calls)):
        for j in g.quantum_slots(ci) + g.classical_slots(ci):
            ct = g.cts[ci][j]
            if ct.kind != "i" or ct.bits == 1:
                continue
            for v in trip_construct_values(ct, int(g.base[ci][j], 16)):
                out.append((ci, tuple(g.with_values(ci, {j: v}))))
    return list(dict.fromkeys(out))


def run_undefined(r, o: Optional["Obs"], rows_by_site) -> Optional[str]:
    """Why the C program is undefined on this input as LLVM defines it, or None: an access outside
    an object in the oracle (oob-load, oob-store), an oracle "ub ..." or "crash ..." note, or a probe
    run that hits an LLVM-undefined §2 row (ub_row) or leaves an object where the oracle does not cut
    first."""
    for n in r.notes:
        if n in ("oob-load", "oob-store") or n.startswith(("ub ", "crash ")):
            return f"the C oracle notes '{n}'"
    if o is not None:
        if _ub(o, rows_by_site):
            return "it executes an LLVM-undefined operation (a CR §2 row outside the domain)"
        if o.oob and not o.cap_ok:
            return "it accesses outside an object"
    return None


def budget_undecided(kr) -> bool:
    """The cost budget stopped this C oracle run before the C program was decided on it: no undefined
    operation noted before the stop (cq-hsan). A stopped run that noted one (an access outside an
    object, a "ub" or "crash" note; the oracle notes it when it happens and keeps running) is outside
    the domain whatever it would do after the budget, so it can be no clean witness of any target:
    it is decided, not unknown (CLAUDE.md Domain; orchestrator decision under it, owner may override)."""
    return (kr is not None and kr.failed and "tripcap" in kr.notes
            and run_undefined(kr, None, {}) is None)


class StoppedReach:
    """Which trip targets a constructed input the cost budget stopped cannot reach after the stop
    (cq-r7-trips; orchestrator decision under CLAUDE.md Domain and CR §6 "range facts", owner may
    override). Nothing runs past the budget; each decision is a fact of the input or of the run's
    prefix the budget allowed, never of the search:

      not run     the loop's function F is never invoked by that call: F is not the call's function
                  and @F has no use in the module but its definition (no call, no address), nor in
                  the driver's setup;
      count       LLVM's ScalarEvolution gives the loop an exact backedge-taken count B that is an
                  expression of F's integer parameters only, F is invoked only by the driver (as
                  above, F the call's function), so every activation of the loop runs h = B(args) + 1
                  header executions and the C oracle reports h - 1 or h trips (gaps: the oracle's
                  trips begun), or, for a quantum-exit loop cut at K, a capped record when h > K: a
                  target t >= 1 with t not in {h - 1, h}, and t <= K or h <= K, is not reached;
      bound       (cq-824x) ScalarEvolution's symbolic maximum backedge-taken count B of the loop,
                  an expression of F's integer parameters only, bounds every activation by
                  h = B(args) + 1 header executions, so the C oracle reports at most h trips and no
                  capped record when h <= K: a target t > h, with t <= K or h <= K, is not reached
                  (117's is_marked loop in grover: at most nmark header executions);

    "count" and "bound" also hold for a loop of a function F that is not the call's function D, when
    D is invoked only by the driver (as above) and F only by direct calls in D (no other use in the
    module or the setup): each parameter of F that B names must be passed, at every such call, the
    same parameter of D or the same integer constant, and takes that value (SSA parameters never
    change). F is then run by that call or not at all, each activation within the bound.

      past it     F is invoked only by the driver and no block reachable from the loop's exits can
                  reach its header or a block before it (so the loop has one activation per run and
                  no guard of it runs after it; F calls no setjmp), and the probe run of the same
                  input (not substituted; the probe counts the oracle's header executions, within
                  the same budget) shows that activation past t + 1 header executions: a target
                  t <= K is not reached (an activation's count only grows)."""

    def __init__(self, spec, g: "Gen", mod: "D.Module", o1: Path, loops: Sequence[Loop]):
        from cqcheck import gaps
        self.spec, self.g, self.mod = spec, g, mod
        text = o1.read_text()
        self.loops = {lp.key(): lp for lp in loops}
        self.btc = gaps.scev_symbolic_counts(o1, LLVM_BIN)
        self.btc_max = gaps.scev_symbolic_counts(o1, LLVM_BIN, symbolic_max=True)
        self.unused: Set[str] = set()       # "@F": defined, no other use in the module or the setup
        # "@F" -> (its only caller "@D", {F's parameter: ("param", D's parameter) | ("const", value)})
        # for an F used only by direct calls in one other function D (cq-824x)
        self.fed: Dict[str, Tuple[str, Dict[str, Tuple[str, str]]]] = {}
        calls: Dict[str, List[Tuple[str, "D.Inst"]]] = {}
        for fn in mod.functions.values():
            for i in fn.insts():
                if i.op == "call" and i.callee in mod.functions:
                    calls.setdefault(i.callee, []).append((fn.name, i))
        for name, fdef in mod.functions.items():
            uses = len(re.findall(re.escape(name) + r"(?![-\w.$])", text))
            if name[1:] in spec.setup:
                continue
            if uses == 1:
                self.unused.add(name)
                continue
            sites = calls.get(name, [])
            callers = {c for c, _ in sites}
            if uses != 1 + len(sites) or len(callers) != 1 or name in callers:
                continue
            caller = mod.functions[next(iter(callers))]
            pmap: Dict[str, Tuple[str, str]] = {}
            for j, (_, pname) in enumerate(fdef.params):
                vals = set()
                for _, i in sites:
                    if len(i.call_args) != len(fdef.params):
                        vals.add(None)
                        continue
                    tok = i.call_args[j].split()[-1] if i.call_args[j].split() else ""
                    if caller.param_index(tok) is not None:
                        vals.add(("param", tok))
                    elif re.fullmatch(r"-?\d+", tok):
                        vals.add(("const", tok))
                    else:
                        vals.add(None)
                if len(vals) == 1 and None not in vals:
                    pmap[pname] = vals.pop()
            self.fed[name] = (caller.name, pmap)
        self._single: Dict[str, bool] = {}

    def _single_entry(self, lp: Loop) -> bool:
        if lp.key() in self._single:
            return self._single[lp.key()]
        f = self.mod.functions[lp.fn]
        ok = not any(i.op == "call" and "setjmp" in i.text for i in f.insts())
        if ok:
            preds = f.preds()
            before, todo = set(), [lp.header]
            while todo:
                b = todo.pop()
                for p in preds.get(b, []):
                    if p not in before and p not in lp.blocks:
                        before.add(p)
                        todo.append(p)
            after = set()
            todo = [s for b in lp.blocks for s in f.blocks[b][-1].successors() if s not in lp.blocks]
            while todo:
                b = todo.pop()
                if b in after or b not in f.blocks:
                    continue
                after.add(b)
                todo += f.blocks[b][-1].successors()
            ok = not (after & (before | lp.blocks))
        self._single[lp.key()] = ok
        return ok

    def _params(self, ci: int, args: Sequence[str]) -> Dict[str, Tuple[int, int]]:
        f = self.mod.functions.get("@" + self.spec.calls[ci]["fn"])
        out: Dict[str, Tuple[int, int]] = {}
        if f is None or len(f.params) != len(args):
            return out
        for j, ((ptext, name), a) in enumerate(zip(f.params, args)):
            ct = self.g.cts[ci][j]
            ty = ptext.split()[0] if ptext else ""
            if (name == f"%{j}" and re.fullmatch(r"i\d+", ty) and ct.kind == "i" and int(ty[1:]) == ct.bits
                    and str(a).startswith("0x")):
                out[name] = (ct.bits, int(a, 16) & ((1 << ct.bits) - 1))
        return out

    def why_not(self, smp: dict, o: Optional["Obs"], loop: str, t: int) -> Optional[str]:
        """Why the stopped input `smp` (probe observation `o`, None when not probed) cannot run `t`
        trips of `loop` after the stop, or None when that is not known."""
        from cqcheck import gaps
        lp = self.loops.get(loop)
        if lp is None:
            return None
        ci = smp["call"]
        d = "@" + self.spec.calls[ci]["fn"]
        if lp.fn in self.unused:
            if d != lp.fn:
                return "not run"
            params = self._params(ci, smp["args"])
        elif lp.fn in self.fed and self.fed[lp.fn][0] == d and d in self.unused:
            dparams = self._params(ci, smp["args"])
            fdef = self.mod.functions[lp.fn]
            params = {}
            for ptext, pname in fdef.params:
                src = self.fed[lp.fn][1].get(pname)
                ty = ptext.split()[0] if ptext else ""
                if src is None or not re.fullmatch(r"i\d+", ty):
                    continue
                w = int(ty[1:])
                if src[0] == "param" and src[1] in dparams and dparams[src[1]][0] == w:
                    params[pname] = dparams[src[1]]
                elif src[0] == "const":
                    params[pname] = (w, int(src[1]) & ((1 << w) - 1))
        else:
            return None
        expr = self.btc.get(loop)
        if t >= 1 and expr is not None:
            b = gaps.scev_eval(expr, params)
            if b is not None:
                h = b + 1
                if t not in (h - 1, h) and (t <= K or h <= K):
                    return "count"
        expr = self.btc_max.get(loop)
        if t >= 1 and expr is not None:
            b = gaps.scev_eval(expr, params)
            if b is not None:
                h = b + 1
                if t > h and (t <= K or h <= K):
                    return "bound"
        if (d == lp.fn and t <= K and "subst" not in smp and o is not None and hdr_cap() <= cost_budget()
                and self._single_entry(lp) and any(h > t + 1 for h in o.t.get(lp.id, []))):
            return "past it"
        return None


def trip_proof(loop: str, t: int, cands: Sequence[Tuple[int, Tuple[str, ...]]], kruns,
               obs: Sequence[Optional["Obs"]], valid: Callable[["Obs"], bool], rows_by_site) -> Tuple[str, Optional[int], str]:
    """The decision above for target `t` of `loop` over constructed inputs `cands`, their C oracle
    runs at K (`kruns`) and their probe observations (`obs`, None when not probed). Returns
    ("found", index, ""), ("ub", index of the first witness, why), or ("missing", None, why)."""
    reach = ub = 0
    first_ub = None
    undecided = []
    for i, kr in enumerate(kruns):
        if kr is None or not trip_hit(kr.events, kr.loops, loop, t):
            continue
        reach += 1
        why = run_undefined(kr, obs[i], rows_by_site)
        if why:
            ub += 1
            if first_ub is None:
                first_ub = (i, why)
            continue
        if not kr.failed and obs[i] is not None and valid(obs[i]):
            return "found", i, ""
        undecided.append(i)
    if reach and not undecided:
        i, why = first_ub
        return "ub", i, (f"outside the domain: each of the {ub} constructed inputs that runs {t} trips of {loop} "
                         f"in the C oracle is undefined as LLVM defines it (CLAUDE.md Domain; cq-oou2), "
                         f"e.g. {{\"call\": {cands[i][0]}, \"args\": {list(cands[i][1])}}}: {why}")
    if not reach:
        return "missing", None, (f"none of {len(cands)} constructed inputs runs {t} trips in the C oracle "
                                 f"(cut at K and uncut, {cost_budget()} header executions each)")
    i = undecided[0]
    kr = kruns[i]
    return "missing", None, (f"{reach} of {len(cands)} constructed inputs run {t} trips, {len(undecided)} of them neither "
                             f"inside the domain nor undefined (e.g. {{\"call\": {cands[i][0]}, \"args\": "
                             f"{list(cands[i][1])}}}: {kr.reason or kr.outcome})")


EXHAUST_BITS = 8                  # CLAUDE.md Inputs: every input when the quantum inputs total <= 8 bits


def exhaustive_inputs(g: "Gen", o1_text: str) -> Optional[List[Tuple[int, Tuple[str, ...]]]]:
    """Every input of every drivers.txt call, when each call's argument values are its quantum
    integer scalars (EXHAUST_BITS bits in all at most) and floating-point classical arguments that
    the function reads only as the angle of a cq_theta_* or cq_phi call; else None (cq-oou2)."""
    out: List[Tuple[int, Tuple[str, ...]]] = []
    # A cq_theta may leave its register at any value (the substitution classes): the enumeration
    # covers the values after it only when each cq_theta rotates a quantum parameter itself, once, in
    # the entry block of a called function (87's c = c0 rotated): then they range as the parameter does.
    entry_ok: Set[str] = set()
    for ci, call in enumerate(g.spec.calls):
        m = re.search(r"^define [^\n]*@" + re.escape(call["fn"]) + r"\(([^\n]*)\)[^\n]*\{\n(.*?)^\}", o1_text,
                      re.M | re.S)
        if not m:
            return None
        entry = re.split(r"^\d+:", m.group(2), maxsplit=1, flags=re.M)[0]
        for line in entry.splitlines():
            line = line.split(";", 1)[0]
            t = re.search(r"call [^@]*@cq_theta_\w+\([^%]*%(\d+), double", line)
            if t and int(t.group(1)) in g.quantum_slots(ci):
                entry_ok.add(line.strip())
    for line in o1_text.splitlines():
        line = line.split(";", 1)[0]
        if re.search(r"call [^@]*@cq_theta_", line) and line.strip() not in entry_ok:
            return None
    for ci, call in enumerate(g.spec.calls):
        if g.fill_slots(ci):
            return None
        m = re.search(r"^define [^\n]*@" + re.escape(call["fn"]) + r"\(([^\n]*)\)[^\n]*\{\n(.*?)^\}", o1_text,
                      re.M | re.S)
        if not m:
            return None
        body = m.group(2)
        q = g.quantum_slots(ci)
        bits = 0
        for j, a in enumerate(call["args"]):
            ct = g.cts[ci][j]
            if not re.search(rf"%{j}(?:,|$)", m.group(1).strip()):
                return None              # parameters named otherwise: not checked
            if j in q:
                if ct.kind != "i":
                    return None
                bits += ct.bits
                continue
            if ct.kind != "f":
                return None
            for line in body.splitlines():
                line = line.split(";", 1)[0]
                if not re.search(rf"%{j}\b", line):
                    continue
                if not (re.search(rf"call [^@]*@cq_theta_\w+\([^,]+, double noundef %{j}\)", line)
                        or re.search(rf"call void @cq_phi\(double noundef %{j}\)", line)):
                    return None
        if bits > EXHAUST_BITS:
            return None
        vals: List[Dict[object, int]] = [{}]
        for j in q:
            vals = [{**v, j: x} for v in vals for x in range(1 << g.cts[ci][j].bits)]
        out += [(ci, tuple(g.with_values(ci, v))) for v in vals]
    return out


TRIP_UNCUT_K = 1 << 30            # cq-97oj (4): the trip counters count uncut


def uncut_k(o1: Path) -> Dict[str, int]:
    """The oracle's per-function K flags that switch the K cutoff off in every defined function (they
    take precedence over CQ_K and the default): a run whose trip counters count uncut."""
    return {m.group(1): TRIP_UNCUT_K for m in re.finditer(r"^define [^@\n]*@([-\w.$]+)\(", o1.read_text(), re.M)}


def _trip_runs(o1: Path, spec, smp: List[dict], uncut: bool = False) -> list:
    """The C oracle's runs of the constructed inputs, cut at K, each within the cost budget, in the
    oracle's trip mode (cq-g8md: no site event, each distinct trip event once): a run's full trace
    (117: every site reach of 4096 header executions) held for a thousand inputs passed the 2 GB cap
    (cq-oou2). Only the distinct trip events are kept (all trip_hit reads besides the loop records)."""
    from cqcheck import oracle
    out = []
    cap = cost_budget()
    for i in range(0, len(smp), 64):
        for r in oracle.run_samples(o1, spec, smp[i:i + 64], timeout_ms=oracle_timeout_ms(cap), tripcap=cap,
                                    k=uncut_k(o1) if uncut else None, trips_only=True):
            seen = set()
            ev = []
            for e in r.events:
                if e.get("ev") == "trip" and (e.get("loop"), e.get("n")) not in seen:
                    seen.add((e.get("loop"), e.get("n")))
                    ev.append(e)
            r.events = ev
            out.append(r)
    return out


def construct_trip_targets(spec, example_dir, g: "Gen", searcher: "Searcher", out: List[dict]) -> None:
    """Fill or prove the empty trip targets of `out` (trip_classes' result) with constructed inputs."""
    cands = trip_constructed_inputs(g)
    if not cands:
        for lpo in out:
            for e in lpo["trips"].values():
                if "empty" in e:
                    e["empty"] += "; no integer argument to construct inputs from (cq-oou2)"
        return
    # cq-824x: and the inputs derived from a trip-0 guard on the parent loop's induction variable
    o1_ = sorted(Path(example_dir).glob("*.O1.ll"))[0]
    known = set(cands)
    cands += [c for c in trip_route_inputs(g, D.read_module(o1_), o1_, searcher.pb.ins.loops, out) if c not in known]
    obs = searcher.observe([(c, list(a)) for c, a in cands])
    o1 = sorted(Path(example_dir).glob("*.O1.ll"))[0]
    smp = [{"call": c, "args": list(a)} for c, a in cands]
    # A loop under a test of a rotated register (117's grover under c[j]) is reached only where a
    # cq_theta leaves it nonzero: each candidate also runs with every substitutable site at 1 and at
    # all ones (theta_reaches' variants; a site fed by a varied argument is not substituted, cq-lvkq).
    # A substituted sample is not probed: its domain is its base's (as the substitution classes).
    mod = D.read_module(o1)
    allowed = {ci: [st for st in D.substituted_sites(mod, spec, ci) if not (st.params & varied_params(spec, ci))]
               for ci in range(len(spec.calls))}
    base_n = len(cands)
    for v in (1, -1):
        for i in range(base_n):
            c, a = cands[i]
            if allowed[c]:
                cands.append((c, a))
                obs.append(obs[i] if searcher.valid(obs[i]) else None)   # its base's domain, when clean
                smp.append({"call": c, "args": list(a), "subst": {st.key(): _site_hex(st, v) for st in allowed[c]}})
    kruns = _trip_runs(o1, spec, smp)
    # cq-97oj (4): the trip counters count uncut, the K cut applies only to the compared run (68: x = 5
    # runs 5 outer trips in C; cut at K the inner loop's cutoff ends the run first). A run's domain
    # stays its compared (cut) run's; the uncut run adds only its trip events. Only a run the cutoff
    # ended differs uncut (any other run never reached a cutoff, so it is the uncut run, cq-g8md).
    capped = [i for i, kr in enumerate(kruns) if kr.outcome.startswith("cap:")]
    for i, ur in zip(capped, _trip_runs(o1, spec, [smp[i] for i in capped], uncut=True)):
        kruns[i].events = kruns[i].events + [e for e in ur.events if e not in kruns[i].events]
    exh = exhaustive_inputs(g, o1.read_text())
    eruns: list = []
    if exh is not None:
        eruns = _trip_runs(o1, spec, [{"call": c, "args": list(a)} for c, a in exh])
        eobs = searcher.observe([(c, list(a)) for c, a in exh])
        if any(r.failed or r.outcome != "ret" or run_undefined(r, o, searcher.rows_by_site) for r, o in zip(eruns, eobs)):
            exh = None
    # cq-hsan: the constructed inputs the cost budget stopped (a run cut there may reach any target later);
    # one that executed an undefined operation before the budget is outside the domain already, and one
    # that cannot reach the target after the stop (StoppedReach) leaves that target decided
    over_all = [i for i, kr in enumerate(kruns) if budget_undecided(kr)]
    reach = StoppedReach(spec, g, mod, o1, searcher.pb.ins.loops) if over_all else None

    def open_stops(loop: str, t: int) -> List[int]:
        return [i for i in over_all if reach.why_not(smp[i], obs[i], loop, t) is None]

    n_tripcap = sum(1 for kr in kruns if kr is not None and kr.failed and "tripcap" in kr.notes)
    ub_only: Set[Tuple[str, str]] = set()     # targets whose in-budget reaches are all undefined
    for lpo in out:
        for target, e in lpo["trips"].items():
            if "empty" not in e:
                continue
            kind, i, why = trip_proof(lpo["loop"], int(target), cands, kruns, obs, searcher.valid,
                                      searcher.rows_by_site)
            if kind == "found":
                lpo["trips"][target] = {"sample": g.add_subst(cands[i][0], list(cands[i][1]), smp[i].get("subst"))}
            elif kind == "ub" and not (stopped := open_stops(lpo["loop"], int(target))):
                if n_tripcap:
                    why += (f"; each of the {n_tripcap} constructed inputs the cost budget of {cost_budget()} stopped "
                            f"either executed an undefined operation before the stop or cannot run {target} trips "
                            f"of {lpo['loop']} after it (cq-r7-trips)")
                lpo["trips"][target] = {"empty": why, "witness": smp[i], "proof": kind}
            elif exh is not None and not any(trip_hit(r.events, r.loops, lpo["loop"], int(target)) for r in eruns):
                lpo["trips"][target] = {"empty": (
                    f"cannot be hit: no input runs {target} trips of {lpo['loop']}: every one of the {len(exh)} inputs "
                    f"of the drivers.txt calls (quantum integers of at most {EXHAUST_BITS} bits, the classical "
                    f"arguments only angles) returns inside the domain in the C oracle with trip counts "
                    f"{sorted({rec['n'] for r in eruns for rec in r.events if rec.get('ev') == 'trip' and rec.get('loop') == lpo['loop']})} "
                    f"(exhaustion; cq-oou2)"), "proof": "exhaustion"}
            elif kind == "ub":
                ub_only.add((lpo["loop"], target))
                # cq-hsan, CR §6 (afef520): the budget stopped some constructed inputs before they
                # could reach it, and an exhausted budget proves nothing: no proof here; the target
                # is uncovered (uncovered_targets) unless a static proof excludes it
                e["empty"] += (f"; every reach within the budget is undefined as LLVM defines it (e.g. "
                               f"{json.dumps(smp[i], sort_keys=True)}), but {len(stopped)} constructed inputs stopped at "
                               f"the cost budget of {cost_budget()} before reaching it: no proof (cq-hsan)")
            else:
                e["empty"] += f"; {why} (cq-oou2)"
    uncovered_targets(spec, example_dir, g, searcher, out, cands, smp, kruns, ub_only,
                      open_stops if over_all else None)


def _arg_distance(g: "Gen", ci: int, args: Sequence[str]) -> int:
    """How far a constructed input lies from its drivers.txt call: the summed distance of its integer
    scalars (signed as their C type), any other difference counting 2^64."""
    d = 0
    for j, (a, b) in enumerate(zip(args, g.base[ci])):
        if a == b:
            continue
        ct = g.cts[ci][j]
        if ct.kind != "i" or not str(a).startswith("0x") or not str(b).startswith("0x"):
            d += 1 << 64
            continue
        x, y = int(a, 16), int(b, 16)
        if ct.signed:
            x, y = _signed(x, ct.bits), _signed(y, ct.bits)
        d += abs(x - y)
    return d


def zero_route(mod: "D.Module", loops: Sequence[Loop], key: str):
    """(function, header, gaps.zero_routes, the parent loop) of the loop `key` (pb.ins.loops: global ids),
    or None when its trip 0 is not of that shape (cq-824x)."""
    from cqcheck import gaps
    lp = next((x for x in loops if x.key() == key), None)
    if lp is None or lp.parent is None or lp.fn not in mod.functions:
        return None
    o = next((x for x in loops if x.id == lp.parent), None)
    if o is None:
        return None
    f = mod.functions[lp.fn]
    rs = gaps.zero_routes(f, lp.header, lp.blocks, o.header, o.blocks, [x.blocks for x in loops if x.fn == lp.fn])
    return (f, lp.header, rs, o) if rs else None


ROUTE_WINDOW = 8              # route inputs: argument values n - 8 .. n + 8 and 0 .. 8 tried on the count


def trip_route_inputs(g: "Gen", mod: "D.Module", o1: Path, loops: Sequence[Loop],
                      out: List[dict]) -> List[Tuple[int, Tuple[str, ...]]]:
    """Constructed inputs derived from the loop bound (cq-824x): for an empty trip-0 target whose
    zero is a guard on the parent loop's induction variable (gaps.zero_routes: the skip comes on that
    loop's trip n), each drivers.txt call of the parent loop's function with one integer argument
    changed so that LLVM ScalarEvolution's backedge-taken count of the parent loop, an expression of
    the function's parameters, is exactly n (n + 1 trips: the cheapest activation that reaches the
    skip). The argument values tried are a window around n and around 0; a candidate only, run on the
    C oracle like every constructed input."""
    from cqcheck import gaps
    res: List[Tuple[int, Tuple[str, ...]]] = []
    sym = None
    for lpo in out:
        if "empty" not in lpo["trips"].get("0", {}):
            continue
        zr = zero_route(mod, loops, lpo["loop"])
        if not zr:
            continue
        f, _, routes, o = zr
        if sym is None:
            sym = gaps.scev_symbolic_counts(o1, LLVM_BIN)
        expr = sym.get(o.key())
        if expr is None:
            continue
        for ci, call in enumerate(g.spec.calls):
            if "@" + call["fn"] != f.name or len(f.params) != len(g.base[ci]):
                continue
            params: Dict[str, Tuple[int, int]] = {}
            slots = {}
            for j, (ptext, name) in enumerate(f.params):
                ct = g.cts[ci][j]
                ty = ptext.split()[0] if ptext else ""
                if (name == f"%{j}" and ty == f"i{ct.bits}" and ct.kind == "i" and ct.bits > 1
                        and str(g.base[ci][j]).startswith("0x")):
                    params[name] = (ct.bits, int(g.base[ci][j], 16) & ((1 << ct.bits) - 1))
                    slots[name] = j
            for name, j in slots.items():
                if j not in g.quantum_slots(ci) + g.classical_slots(ci) or not re.search(re.escape(name) + r"(?![-\w.$])", expr):
                    continue
                w = params[name][0]
                for r in routes:
                    for x in sorted({v for v in range(r.trips - ROUTE_WINDOW, r.trips + ROUTE_WINDOW + 1)}
                                    | set(range(ROUTE_WINDOW + 1))):
                        if 0 <= x < 1 << (w - 1) and gaps.scev_eval(expr, {**params, name: (w, x)}) == r.trips:
                            res.append((ci, tuple(g.with_values(ci, {j: x}))))
    return list(dict.fromkeys(res))


UNCOVERED_LISTED = 5          # stopped inputs named in an uncovered line (all are counted)


def uncovered_targets(spec, example_dir, g: "Gen", searcher: "Searcher", out: List[dict], cands, smp, kruns,
                      ub_only: Optional[Set[Tuple[str, str]]] = None,
                      open_stops: Optional[Callable[[str, int], List[int]]] = None) -> None:
    """The trip targets still empty after the search and the constructed inputs within the budget
    (owner rulings 2026-11-01 on 117, cq-g8md, cq-hsan; CR §6, coverage). Nothing runs past the
    budget. A target LLVM's or TripFacts' static proofs exclude (gaps.loop_facts) is left to them
    (dead). Of the rest, while the budget stopped some constructed input (its cut run may reach any
    target later), each target is

      uncovered  listed with the constructed inputs the budget stopped (how many, the nearest the
                 drivers.txt call first, base inputs before substituted ones) and their cost "> budget":
                 whether one of them reaches it is not known. Never compared, never green, never dead
                 (CR §6, CQ_spec afef520: an exhausted budget proves nothing; cq-3nla, cq-hsan), and so
                 for a target every in-budget reach of which is undefined (`ub_only`: construct_trip_targets
                 found no proof since the budget stopped an input).

    With no stopped input the target stays as construct_trip_targets left it (MISSING: no constructed
    input reaches it inside the domain, each run to its end). A stopped input counts only for the
    targets it may reach after the stop (`open_stops(loop, t)`: the stopped inputs StoppedReach does
    not decide for that target; cq-r7-trips)."""
    from cqcheck import gaps
    todo = [(lpo, t) for lpo in out for t, e in lpo["trips"].items() if "empty" in e and "proof" not in e]
    if not todo:
        return
    over_all = [i for i, kr in enumerate(kruns) if budget_undecided(kr)]
    if not over_all:
        return
    facts = gaps.loop_facts(example_dir, LLVM_BIN, spec)
    todo = [(lpo, t) for lpo, t in todo if not facts.get(lpo["loop"], gaps.LoopFacts()).impossible(lpo["loop"], int(t))]
    budget = cost_budget()
    o1 = sorted(Path(example_dir).glob("*.O1.ll"))[0]
    for lpo, t in todo:
        over = open_stops(lpo["loop"], int(t)) if open_stops else list(over_all)
        if not over:
            continue
        # cq-824x: a lower bound N on the header executions of every input reaching it (gaps.zero_trip_cost);
        # N > budget: unreachable within the budget, said with N, still uncovered (never green)
        need = None
        if int(t) == 0:
            zr = zero_route(D.read_module(o1), searcher.pb.ins.loops, lpo["loop"])
            need = gaps.zero_trip_cost(o1, LLVM_BIN, zr[0], zr[1], zr[2]) if zr else None
            if need and need[0] <= budget:
                need = None
        over.sort(key=lambda i: ("subst" in smp[i], _arg_distance(g, cands[i][0], cands[i][1]), i))
        listed = [{k: v for k, v in smp[i].items()} for i in over[:UNCOVERED_LISTED]]
        names = "; ".join(json.dumps(w, sort_keys=True) for w in listed)
        zero = f" ({lpo['zero']})" if int(t) == 0 and lpo.get("zero") else ""
        ub = (" Every in-budget reach of it is undefined as LLVM defines it, which proves nothing while the "
              "budget stopped inputs (cq-hsan)." if ub_only and (lpo["loop"], t) in ub_only else "")
        if need:
            lpo["trips"][t] = {
                "empty": (f"uncovered: unreachable within the budget: needs {need[0]} header executions: every input "
                          f"that runs {t} trips of {lpo['loop']}{zero} executes at least {need[0]} loop headers in the "
                          f"C oracle before it, more than the cost budget of {budget}: {need[1]}; {len(over)} "
                          f"constructed inputs ran past the budget and were stopped there, the nearest the drivers.txt "
                          f"call: {names}.{ub} Never compared, never green (CR §6; cq-g8md; cq-824x)"),
                "uncovered": {"stopped": listed, "n_stopped": len(over), "cost": f"> {budget}", "budget": budget,
                              "needs": need[0], "bound": need[1]}}
            continue
        lpo["trips"][t] = {
            "empty": (f"uncovered: not found: no input within the cost budget of {budget} loop-header executions (C oracle) "
                      f"runs {t} trips of {lpo['loop']}{zero}; {len(over)} constructed inputs ran past the budget "
                      f"(cost > {budget} each) and were stopped there, nothing runs past it, so whether they reach "
                      f"it is not known; the nearest the drivers.txt call: {names}.{ub} Never compared, never "
                      f"green (CR §6; cq-g8md)"),
            "uncovered": {"stopped": listed, "n_stopped": len(over), "cost": f"> {budget}", "budget": budget}}


def confirm_trips(ss: SampleSet, trip_run: Callable[[dict], Tuple[List[dict], List[dict]]]) -> List[str]:
    """Check the trip samples against the C oracle's trip counters. `trip_run(sample)` returns the
    oracle's events and T2 loop records for one sample (oracle.run_samples: SampleRun.events,
    SampleRun.loops), loops spelled per T1; it raises when the sample cannot run. A K+1 sample of a
    quantum-exit loop is confirmed by a capped record (trip_hit). Returns the disagreements."""
    bad = []
    for lp in ss.classes["trips"]["loops"]:
        for target, e in lp["trips"].items():
            if "sample" not in e:
                continue
            try:
                evs, recs = trip_run(ss.samples[e["sample"]])
            except Exception as x:  # noqa: BLE001 - a sample the oracle cannot run is a disagreement
                bad.append(f"{ss.example}: loop {lp['loop']}: sample {e['sample']}: {x}")
                continue
            if not trip_hit(evs, recs, lp["loop"], int(target)):
                ns = [int(x["n"]) for x in evs if x.get("ev") == "trip" and x.get("loop") == lp["loop"]]
                cs = [int(x["n"]) for x in recs if x.get("loop") == lp["loop"] and x.get("capped") is True]
                bad.append(f"{ss.example}: loop {lp['loop']}: sample {e['sample']} "
                           f"gives trips {ns} (cut at K: {cs}) in the C oracle, the class says {target}")
    return bad


REQUIRED_CLASSES = ("edge", "specials", "totalization", "trips", "random_seed", "exhaustive")


def check_sample_set(spec: DriverSpec, ss: SampleSet) -> List[str]:
    """The acceptance of cq-w0-chk-drivers for one example: every class present, or empty with a
    reason. Returns the problems."""
    bad = []
    n = len(ss.samples)
    if set(ss.classes) != set(REQUIRED_CLASSES):
        bad.append(f"classes {sorted(ss.classes)}")

    def per_call(name, d):
        for ci in range(len(spec.calls)):
            e = d.get(str(ci))
            if e is None:
                bad.append(f"{name}: call {ci} missing")
            elif "samples" in e:
                if not e["samples"] or any(not (0 <= i < n) for i in e["samples"]):
                    bad.append(f"{name}: call {ci}: bad samples")
            elif not e.get("empty"):
                bad.append(f"{name}: call {ci}: neither samples nor a reason")
    c = ss.classes
    per_call("edge", c.get("edge", {}))
    per_call("specials", c.get("specials", {}))
    per_call("exhaustive", c.get("exhaustive", {}))
    per_call("random_seed.quantum", c.get("random_seed", {}).get("quantum", {}))
    per_call("random_seed.classical", c.get("random_seed", {}).get("classical", {}))
    t = c.get("totalization", {})
    if not t.get("rows") and not t.get("empty"):
        bad.append("totalization: no rows and no reason")
    for r in t.get("rows", []):
        if not r.get("samples") and not r.get("empty"):
            bad.append(f"totalization: {r.get('site')} {r.get('row')}: neither samples nor a reason")
    tr = c.get("trips", {})
    if not tr.get("loops") and not tr.get("empty"):
        bad.append("trips: no loops and no reason")
    for lp in tr.get("loops", []):
        for target in (0, K - 1, K, K + 1):
            e = lp["trips"].get(str(target))
            if not e or ("sample" not in e and not e.get("empty")):
                bad.append(f"trips: {lp['loop']} trip {target}: neither a sample nor a reason")
    for i, s in enumerate(ss.samples[:len(spec.calls)]):
        if s["call"] != i:
            bad.append(f"sample {i} is not the drivers.txt call {i}")
    return bad


def _summary(ss: SampleSet) -> str:
    c = ss.classes
    rows = c["totalization"]["rows"]
    hit = sum(1 for r in rows if r.get("samples"))
    lps = c["trips"]["loops"]
    tr_hit = sum(1 for lp in lps for e in lp["trips"].values() if "sample" in e)
    return (f"{ss.example}: {len(ss.samples)} samples; rows {hit}/{len(rows)} hit; "
            f"trip targets {tr_hit}/{4 * len(lps)} found")


def domain_problems(spec: DriverSpec, example_dir: Path, ss: SampleSet) -> List[str]:
    """Every sample of the set (the drivers.txt calls aside, which are spec input data, cq-b4re; and
    those with cq_theta substitutions, which the probe cannot run) inside
    the C program's domain as the oracle runs it: a probe run that leaves an object at a memory site
    must be a run the oracle cuts at K before any out-of-object access (Obs.cap_ok, cq-b19i).
    Returns the samples that are not."""
    example_dir = Path(example_dir)
    with tempfile.TemporaryDirectory(prefix=f"cqd-{spec.example}-") as tmp, \
            ProbeBuild(spec, example_dir, Path(tmp)) as pb:
        obs = pb.run(ss.samples)
        flagged = [(i, o) for i, o in enumerate(obs)
                   if o.oob and "subst" not in ss.samples[i] and i >= len(spec.calls)]
        if flagged:
            confirm_cap(pb, [(ss.samples[i]["call"], tuple(ss.samples[i]["args"])) for i, _ in flagged],
                        [o for _, o in flagged])
    return [f"{spec.example}: sample {i} {ss.samples[i]} accesses outside its object at "
            f"{sorted(o.oob)} in the C program, also as the oracle runs it"
            for i, o in flagged if not o.cap_ok]


def _one(n: str, confirm: bool = False):
    d = D.example_dir(n)
    spec = D.driver_spec(n, d)
    ss = sample_set(spec, d)
    bad: List[str] = []
    if confirm:
        from cqcheck import oracle
        o1 = sorted(d.glob("*.O1.ll"))[0]

        # every trip sample in one oracle batch (cq-pz9h); trip_run looks its run up
        idx = sorted({e["sample"] for lp in ss.classes["trips"]["loops"] for e in lp["trips"].values()
                      if "sample" in e})
        by_key = {json.dumps(ss.samples[i], sort_keys=True): r
                  for i, r in zip(idx, oracle.run_samples(o1, spec, [ss.samples[i] for i in idx]))}

        def trip_run(smp):
            r = by_key.get(json.dumps(smp, sort_keys=True)) or oracle.run_samples(o1, spec, [smp])[0]
            if r.failed:
                raise oracle.OracleError(f"oracle: sample {smp} cannot run: {r.reason}")
            return r.events, r.loops
        bad = confirm_trips(ss, trip_run) + domain_problems(spec, d, ss)
    return n, spec, ss, bad


def main(argv=None) -> int:
    import argparse
    import concurrent.futures as cf
    ap = argparse.ArgumentParser(prog="cqcheck.sampling")
    ap.add_argument("examples", nargs="*")
    ap.add_argument("-j", type=int, default=int(os.environ.get("CQCHECK_JOBS", "2")))
    ap.add_argument("--verbose", action="store_true")
    ap.add_argument("--confirm", action="store_true",
                    help="check every trip sample against the C oracle, and every sample against the "
                         "C program's domain as the oracle runs it (cut at K)")
    a = ap.parse_args(argv)
    names = a.examples or D.all_examples()
    names = [n for n in names]
    status = 0

    with cf.ProcessPoolExecutor(max_workers=a.j) as ex:
        futs = {ex.submit(_one, n, a.confirm): n for n in names}
        for fu in cf.as_completed(futs):
            n = futs[fu]
            try:
                n, spec, ss, unconfirmed = fu.result()
            except Exception as e:  # noqa: BLE001
                print(f"{n}: ERROR {e}")
                status = 1
                continue
            bad = check_sample_set(spec, ss) + unconfirmed
            print(_summary(ss) + ("" if not bad else f"  PROBLEMS: {bad}"))
            if bad:
                status = 1
            if a.verbose:
                print(json.dumps(ss.classes["totalization"], indent=1))
                print(json.dumps(ss.classes["trips"], indent=1))
    return status


if __name__ == "__main__":
    raise SystemExit(main())
