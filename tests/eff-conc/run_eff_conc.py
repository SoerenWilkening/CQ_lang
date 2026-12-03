#!/usr/bin/env python3
"""tests/eff-conc (cq-w1-eff-conc): rule 24 probes through the real cq-lower plugin.

For probes/conc.O1.ll and probes/setjmp.O1.ll it checks, and fails on:
  - cq-lower (with its built-in structural verifier) exits 0, and plain cq-verify accepts the output;
  - p_vol_internal drops `volatile` (an unobservable access is the plain one), while
    p_vol_observable puts both volatile accesses to @obs_counter on the bus (cq-6b2i1) and p_atomic_classical's atomic store and load of its internal global stay host accesses (rules 20 (c), 24: an
    atomic access is the ordinary access, and the global is host-resident);
  - every entry is §6-equal to its own C program (`python3 -m cqcheck user`, the C oracle).
ERRORS (probes that must make cq-lower exit non-zero with a named message) is empty since cq-lyzw.
p_sj_* (setjmp.O1.ll) are 101's construction (rule 24's one pairing by operand): a longjmp is an escaped
flag the clone returns beside its result, the setjmp join a select on it; no host setjmp/longjmp call is
left. p_sjh_* (setjmp_host.O1.ll): outside the pairing the host calls stay. setjmp_class.O1.ll and the former error probes (setjmp_effect, _nested, _wrapper, _wrapper_p20/p21)
are the class (cq-lyzw: explicit control flow before the final taint, Setjmp.cpp). vol_observable.O1.ll, vol_rail.O1.ll, vol_lvalue.O1.ll:
an observable volatile access is a bus access (cq-6b2i1, SPEC_ISSUES). Variants: scalar quantum result, void clone with a pure continuation, classical result, quantum
value on the escaped arm (the != 0 test).
p_vol_local is 32's shape (cq-r4cz): the unobservable volatile slot pair forwards as the plain access;
p_atomic_rmw is 94's (M4): atomicrmw on a slot cell is load + add + store.
The owned example's acceptance is `python3 -m cqcheck run 48_volatile_global --oracle both` (the bead).
Outputs go to build/tests/eff-conc/out/.
"""
import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cqtest  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
PROBES = Path(__file__).parent / "probes"
ENTRIES = ["p_vol_internal", "p_vol_observable", "p_atomic_classical", "p_vol_local", "p_atomic_rmw"]
ERRORS = {}
MODULES = {"conc.O1.ll": ENTRIES, "setjmp.O1.ll": ["p_sj_scalar", "p_sj_void", "p_sj_classical", "p_sj_qarm"],
           "conc_widen.O1.ll": ["p_join_result", "p_vol_atomic", "p_runtime_routine"],
           "conc_rmw.O1.ll": ["p_rmw_qram"],
           "conc_vglobal.O1.ll": ["p_vol_global_store"],   # cq-1jvr6
           # Rule 5's in-place form over its class, against the C program.
           "inplace_forms.O1.ll": ["f_add_cells", "f_old", "f_new", "f_chain", "f_ends", "f_under", "f_select", "f_bool",
                                   "f_fneg", "f_fwd"],
           # cq-py5f: rule 24 over its class (a join asking for the result, a volatile atomic access).
           
           
           # Rule 24: outside the one pairing, the host calls as they stand; a longjmp under a quantum predicate abort_i1.
           "setjmp_host.O1.ll": ["p_sjh_local", "p_sjh_two", "p_sjh_pred"],
           # cq-lyzw (rule 24 over its class): setjmp/longjmp as explicit control flow; formerly error probes.
           "setjmp_class.O1.ll": ["p_sjc_samefn", "p_sjc_depth3", "p_sjc_value", "p_sjc_retry", "p_sjc_two",
                                  "p_sjc_ptr", "p_sjc_loop"],
           "setjmp_effect.O1.ll": ["setjmp_effect_error"], "setjmp_nested.O1.ll": ["setjmp_nested_error"],
           "setjmp_wrapper.O1.ll": ["setjmp_wrapper_error"], "setjmp_wrapper_p20.O1.ll": ["p20"],
           "setjmp_wrapper_p21.O1.ll": ["p21"],
           # cq-6b2i1: an observable volatile access is a bus access; the overlay makes it a host access.
           "vol_observable.O1.ll": ["vol_quantum_observable", "p_vol_obs_pred"],
           "vol_rail.O1.ll": ["p_vol_rail_store", "p_vol_rail_load", "p_vol_local_rail"],
           "vol_lvalue.O1.ll": ["v1", "v2", "v3", "vl1", "vl3", "vl5", "vp_host", "vp_quantum", "vp_ctl", "vp_rail",
                                "vs_pred", "vc"],
           "conc_tls.O1.ll": ["p_tls", "p_mutex_init"],
           # cq-lyzw (rule 24 with rule 21): an atomic read-modify-write through a pointer rail.
           "conc_rmw_fat.O1.ll": ["p_rmw_fat", "p_cas_fat"],
           # cq-lyzw (rule 24, 106): thread calls collapsed in the IR.
           "conc_threads.O1.ll": ["p_join_qresult"],
           # cq-20fz (rule 24 with rules 19 and 27): a run-time start routine (a table load; an address rail), a
           # bodiless routine on the root list handed quantum memory (its declared clone), a join of a quantum
           # job's result; a global pthread_t; a join whose result pointer is null at run time.
           "conc_threads_rt.O1.ll": ["p_thr_plain", "p_thr_qresult", "p_thr_table", "p_thr_qsel", "p_thr_ext",
                                     "p_thr_global", "p_thr_nullres"],
           # cq-j2r0j (rules 19, 27): a declared clone's returned result is a kept copy and its twin runs.
           "decl_ret.O1.ll": ["p_ret"],
           "conc_threads_noask.O1.ll": ["p_thr_noask"],
           "conc_threads_indirect.O1.ll": ["p_runtime_qjob"],
           # cq-il07 (rule 24): a volatile read of an internal constant under a quantum predicate (musl exp10l).
           "vol_const_pred.O1.ll": ["e_vol_const_pred"]}
_SJ = (r"cq_template_select_i32", r"call [^\n]*@(setjmp|longjmp)\(")
_NOSJ = (None, r"call [^\n]*@(setjmp|longjmp)\(")
_NOVOLFX = r"volatile"   # no plain volatile access and no `volatile_store`/`volatile_load` effect entry
_THR = r'call [^\n]*@(pthread_|"\\01_pthread_)'   # rule 24: no thread call is left
# Rule 27 root lists (-cq-roots, and CQ_ROOTS_EXTRA for the checker's stand-in) per module.
ROOTS = {"conc_threads_rt.O1.ll": ["ext_job"], "decl_ret.O1.ll": ["ext_job"]}
# Rules 5, 20 (cea271425, cq-iyl1a): at a classical address the in-place form and a load whose copy would be undone act
# on the cell handle: op's gate right after a cqrt_cell_<w> of addr ("" any address)
_CELL = lambda w, addr, op: (r"(%\d+) = call i32 @cqrt_cell_" + w + r"\([^\n]*" + addr + r"[^\n]*\n\s*call void @cqrt_" + op
                             + "_" + w + r"\(i32 \1")
# entry -> (regex that must match its body, regex that must not)
SHAPES = {"p_vol_internal": (None, r"volatile"),
          "p_vol_observable": (r"cqrt_qram_load_i32_hl\([^\n]*@obs_counter[\s\S]*cqrt_qram_store_i32_hl\([^\n]*@obs_counter",
                               r"volatile"),
          # rules 20 (c), 24: acell is host-resident (24cdcb35e), its atomic accesses the host's ordinary ones
          "p_atomic_classical": (r"store atomic i32 %\d+, ptr @acell[\s\S]*load atomic i32, ptr @acell",
                                 r"cqrt_\w+\([^\n]*@acell"),
          "p_vol_local": (None, r"volatile"),
          "p_atomic_rmw": (_CELL("i32", "", "addc"), r"atomicrmw"),
          "f_add_cells": (None, None), "f_old": (_CELL("i32", "@g1", "addc"), None), "f_new": (_CELL("i32", "@g2", "ry") + r"[^\n]*\n\s*call void @cqrt_xorc_i32\(i32 \1", None),
          "f_chain": (r"cqrt_qram_swap_i32_hl", None), "f_ends": (_CELL("i32", "@g2", "addc"), None),
          "f_under": (r"cqrt_qram_swap_i32_hl\([^\n]*@g1[\s\S]*cq_template_select_i32\([\s\S]*cqrt_qram_swap_i32_hl\([^\n]*@g1",
                      r"cqrt_qram_swap_\w*_controlled"), "f_select": (r"cq_template_select_i32", None),
          "f_bool": (_CELL("i1", "@b2", "xorc"), None), "f_fneg": (r"cqrt_qram_swap_f64_hl", None), "f_fwd": (None, None),
          "p_join_result": (r"call i32 @job\(", _THR),
          "p_rmw_qram": (r"cqrt_qram_swap_i32\(i32 %\d+, i32 %\d+, i32 %\d+\)[\s\S]*cqrt_qram_store_i32\(", r"atomicrmw|cmpxchg"),
          "p_runtime_routine": (r"@__cq_clone_at\(", _THR),   # a bus load is a rail: an address rail
          "p_vol_atomic": (r"cqrt_qram_store_i32_hl\([^\n]*@vcell[\s\S]*cqrt_cell_i32\([^\n]*@vcell", r"volatile"),
          "p_sj_scalar": _SJ, "p_sj_void": _SJ, "p_sj_classical": _SJ, "p_sj_qarm": _SJ,
          "vol_quantum_observable": (r"cqrt_qram_store_i32_hl\([^\n]*@sink", _NOVOLFX),
          "p_vol_obs_pred": (r"cqrt_qram_store_i32_hl_controlled\([^\n]*@sink", _NOVOLFX),
          "p_tls": (r"llvm.threadlocal.address", None), "p_mutex_init": (None, r"@pthread_"),
          "p_vol_rail_store": (r"cqrt_qram_store_i32\(", _NOVOLFX),
          "p_vol_rail_load": (r"cqrt_qram_load_i32\(", _NOVOLFX),
          "p_vol_local_rail": (r"cqrt_qram_store_i32\(", _NOVOLFX),
          "v1": (None, _NOVOLFX), "v2": (r"cqrt_cell_i32\([^\n]*@g2", _NOVOLFX),
          "v3": (r"cqrt_qram_store_i32_hl\([^\n]*@g3[\s\S]*cqrt_qram_store_i32_hl\([^\n]*@g3", _NOVOLFX),
          "vl1": (r"cqrt_qram_store_i32_hl\([^\n]*@gv1[\s\S]*cqrt_cell_i32\([^\n]*@gv1", _NOVOLFX),
          "vl3": (None, _NOVOLFX), "vl5": (r"cqrt_cell_i32\([^\n]*@gv5", _NOVOLFX),
          # rule 24: at a classical address under a quantum predicate the load is not `_controlled`: the cell itself
          "vp_host": (r"cqrt_cell_i32\([^\n]*@gp", _NOVOLFX + r"|qram_load_i32_hl_controlled|cqrt_\w+_controlled\([^\n]*@gp"),
          "vp_quantum": (r"cqrt_qram_load_i32_hl\([^\n]*@gq[\s\S]*cqrt_qram_store_i32_hl_controlled\([^\n]*@gq",
                         _NOVOLFX + r"|qram_load_i32_hl_controlled"),
          "vp_ctl": (None, _NOVOLFX),
          "vp_rail": (r"cqrt_qram_load_i32_controlled\([\s\S]*cqrt_qram_store_i32_controlled\(", _NOVOLFX),
          "vs_pred": (r"cqrt_qram_store_i32_hl_controlled\([^\n]*@gs", _NOVOLFX),
          "vc": (r"cqrt_cell_i32\(", _NOVOLFX),
          "p_rmw_fat": (None, r"atomicrmw|cmpxchg"), "p_cas_fat": (None, r"atomicrmw|cmpxchg"),
          "p_sjh_local": (r"call i32 @setjmp\(", None), "p_sjh_two": (r"call i32 @setjmp\(ptr[^\n]*@twice", None),
          "p_sjh_pred": (r"call i32 @setjmp\([\s\S]*cqrt_abort_i1\(", r"call [^\n]*@longjmp\("),
          "p_vol_global_store": (r"cqrt_qram_store_i32\w*\(", None),   # cq-1jvr6
          "e_vol_const_pred": (r"call i32 @__cq_q_p_vol_const_pred_\d+\(", None),
          "p_join_qresult": (r"call ptr @qjob\(", _THR),
          "p_thr_plain": (r"call ptr @boxjob\(", _THR), "p_thr_qresult": (r"call i32 @qret\(", _THR),
          "p_thr_table": (r"@__cq_clone_resolve\(", _THR), "p_thr_qsel": (r"@__cq_clone_at\(", _THR),
          "p_thr_ext": (r"call i32 @__cq_q_ext_job_0_t\([\s\S]*call void @__cq_q_ext_job_0_t_unc\(", _THR), "p_thr_global": (None, _THR),
          "p_thr_nullres": (r"call i32 @qret\(", _THR), "p_thr_noask": (r"call ptr @njob\(", _THR),
          "p_runtime_qjob": (r"@__cq_clone_resolve\(", _THR),
          "p_ret": (r"call i32 @__cq_q_ext_job_1_t\([\s\S]*cqrt_copy_i64\([\s\S]*call void @__cq_q_ext_job_1_t_unc\(", None)}
for _e in MODULES["setjmp_class.O1.ll"] + ["setjmp_effect_error", "setjmp_nested_error", "setjmp_wrapper_error",
                                            "p20", "p21"]:
    SHAPES[_e] = _NOSJ


def body(module: str, fn: str) -> str:
    m = re.search(r"^define [^\n]*@" + re.escape(fn) + r"\(.*?^}", module, re.S | re.M)
    return m.group(0) if m else ""


def lower(a, src: Path, dest: Path):
    extra = []
    if src.name in ROOTS:
        rf = dest.with_suffix(".roots")
        rf.write_text("".join(r + "\n" for r in ROOTS[src.name]))
        extra = [f"-cq-roots={rf}"]
    return subprocess.run([a.opt, f"-load-pass-plugin={a.plugin}", "-passes=cq-lower", *extra, "-S", str(src), "-o",
                           str(dest)], capture_output=True, text=True)


def lowered(a, mod: str, d: Path, memo={}):
    """The lowering of module `mod` into `d` (cq-lower and plain cq-verify), memoized: (path, None) or (None, failure)."""
    if (mod, d) not in memo:
        dest = d / mod.replace(".O1.ll", ".lowered.ll")
        r = lower(a, PROBES / mod, dest)
        if r.returncode != 0:
            memo[mod, d] = None, "FAIL cq-lower " + mod + ": " + r.stderr.strip()
        else:
            v = subprocess.run([a.opt, f"-load-pass-plugin={a.plugin}", "-passes=cq-verify", "-disable-output",
                                str(dest)], capture_output=True, text=True)
            memo[mod, d] = (None, "FAIL cq-verify " + mod + ": " + v.stderr.strip()) if v.returncode != 0 else (dest, None)
    return memo[mod, d]


def check_entry(a, mod: str, e: str, d: Path) -> int:
    lowered_path, err = lowered(a, mod, d)
    if err:
        print(err)
        return 1
    probe = PROBES / mod
    text = lowered_path.read_text()
    b = body(text, e)
    why = []
    if not b:
        why.append("no lowered body")
    must, mustnot = SHAPES[e]
    if must and not re.search(must, b):
        why.append("missing: " + must)
    if mustnot and re.search(mustnot, b):
        why.append("present: " + mustnot)
    c = subprocess.run([sys.executable, "-m", "cqcheck", "user", "--o1", str(probe), "--lowered", str(lowered_path),
                        "--entry", e, *cqtest.light()], capture_output=True, text=True, cwd=ROOT / "checker",
                       env=dict(os.environ, CQ_ROOTS_EXTRA=",".join(ROOTS.get(mod, []))))
    if c.returncode != 0 or "PASS" not in c.stdout + c.stderr:
        why.append("cqcheck user: " + (c.stdout + c.stderr).strip()[-2000:])
    print(f"{'ok' if not why else 'FAIL':4} {e}" + "".join("\n     " + x for x in why))
    return bool(why)


def check_files(a, out: Path) -> int:
    """The checks that are not one entry's: ERRORS and each module's lowering."""
    failures = 0
    for name, text in ERRORS.items():
        r = lower(a, PROBES / name, out / ("err_" + name))
        ok = r.returncode != 0 and text in r.stderr
        failures += not ok
        print(f"{'ok' if ok else 'FAIL':4} {name}" + ("" if ok else "\n     expected: " + text + "\n     got: " +
                                                        (r.stderr.strip() or "exit 0")))
    for mod in MODULES:
        _, err = lowered(a, mod, out)
        if err:
            print(err)
            failures += 1
    return failures


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--plugin", required="--list" not in sys.argv)
    ap.add_argument("--opt", required="--list" not in sys.argv)
    ap.add_argument("--entry", action="append", help="check only these entries")
    cqtest.add_args(ap)
    a = ap.parse_args()
    out = ROOT / "build" / "tests" / "eff-conc" / "out"
    out.mkdir(parents=True, exist_ok=True)
    units = []
    for mod, entries in MODULES.items():
        for e in entries:
            if a.entry and e not in a.entry:
                continue
            k = mod.replace(".O1.ll", "") + ":" + e
            units.append((k, lambda mod=mod, e=e, k=k: check_entry(a, mod, e, cqtest.unit_out(a, out, k))))
    failures = cqtest.run(a, units, lambda: check_files(a, out))
    if a.list:
        return 0
    print("FAIL" if failures else "ok", f"({failures} failing)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
