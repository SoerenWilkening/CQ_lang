#!/usr/bin/env python3
"""tests/eff-keep (cq-4xyix): CR rule 5 Tape region and rule 17 Memory through the real cq-lower plugin.

cq_tape_begin(id) / cq_tape_end() (CQ.h) are the run-time primitives keep_begin(id) / keep_end() (CR §1.3, BACKEND_ABI
§1.16). Inside a region, the code between the markers and every `_keep` clone a call there reaches (the static answer
for callees, `__cq_q_<fn>_<mask>_keep`), a store's value and control rails follow their producers, a load copy is
`h = cqrt_keep_<W>()` with the load XORed into it, a loading callee's result is copied into a tape rail and zeroed by
its twin right after the call, a no-twin `_keep` clone returns its result in a tape rail, a controlled load stays
controlled and a kept a_K is a tape rail. Each probe entry runs a region R on a tape and then cq_invert(R) on it. Per probe file it checks, and fails on:
  - cq-lower (its structural verifier included) exits 0, and plain cq-verify accepts the output;
  - per entry: one cqrt_keep_begin / cqrt_keep_end per __cq_tape_begin / __cq_tape_end of its .O1.ll, and no CQ.h
    surface call or asm fence left;
  - in the entries' regions and in every `_keep` clone: each rail a cqrt_alloc, a template or a bus load makes is freed
    (cqrt_free), pushed for a reverse loop (cqrt_push) or returned; a cqrt_keep_<W> rail is never freed; no store sits in
    rule 8's X bracket (not_i1 right before it);
  - the entry-specific shapes of SHAPES.
  - the §6 run, per entry of SIX (python3 -m cqcheck user --tape-clean: §6-equal to the C program, every tape rail 0 at
    exit; $CQCHECK_JOBS as cqcheck reads it); `--no-check` skips it, `--check-all` adds the entries outside SIX;
  - with the §6 run, per entry of RESTORED: every tape rail 0 and the cells the C oracle disagrees on restored;
  - with the §6 run, each of MUTANTS (kh_init's lowered body mutated by hand) is rejected on a memory output.
Outputs go to build/tests/eff-keep/out/.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tests"))
import cqtest  # noqa: E402
PROBES = Path(__file__).parent / "probes"
CHECKED = {"kept_store_undo.O1.ll": ["main"],
           "keep.O1.ll": ["ka_store", "ka_xor", "kb_stores", "kb_merge", "kc_overtaken", "kd_callee", "ke_loop",
                          "ke_addr", "kf_mem", "kh_init", "kg_result", "kh_loadstore", "ki_paths", "kj_addrload", "kk_classloop",
                          "kl_rec", "km_merge", "kn_notwin", "ko_loopcall", "kp_memmove", "kq_reg", "kr_image"],
           "walk.O1.ll": ["w_fwd_undo", "w_fwd", "w_two_tapes", "w_nested"],
           "repoint.O1.ll": ["rp_undo", "rp_ctl_off", "rp_control", "rp_control_flip"],
           "gen_result.O1.ll": ["g_res", "g_list", "g_tid", "g_loop"]}
# every checked entry but w_fwd (forward only: its tape is not clean, by design), kr_image (cq-5qbx7, a checker gap) and
# rp_control_flip (cq-4to9o, a C-oracle gap: checked by RESTORED instead)
SIX = {e for es in CHECKED.values() for e in es} - {"w_fwd", "kr_image", "rp_control_flip"}
# entry -> what cqcheck user --tape-clean must say where the C oracle's inverse is not the adjoint: every tape rail 0, and
# each cell the oracle disagrees on holds its value from before the region (R then cq_invert(R) is the identity).
RESTORED = {"rp_control_flip": r"memory output (g differs at byte 0: ours 5|h differs at byte 0: ours 1) "}
# The C oracle is not vacuous (with the §6 run): each mutant of kh_init's lowered body (old -> new, count 1) must FAIL
# cqcheck user without --tape-clean, on a memory output: the cell is 9 before R, and only R's own slot puts it back.
MUTANTS = [
    ("the inverse store on a fresh slot (another tape) instead of R's",
     "  call void @cqrt_invert_begin()\n  call void @cqrt_keep_begin(i32 10)\n",
     "  call void @cqrt_invert_begin()\n  call void @cqrt_keep_begin(i32 99)\n"),
    ("the store in the inverted tape region run forward (its tape region gone: a kept store, a flush point)",
     "  call void @cqrt_invert_begin()\n  call void @cqrt_keep_begin(i32 10)\n  call void @__cq_q_redo_store_1_keep(i32 %2)\n"
     "  call void @cqrt_keep_end()\n",
     "  call void @cqrt_invert_begin()\n  call void @__cq_q_redo_store_1_keep(i32 %2)\n"),
]
# (entry or function, regex that must match its lowered body, what it shows)
SHAPES = [
    ("main", r"call void @__cq_q_redo_store_1_keep\(", "the callee inside the region is its _keep clone"),
    ("__cq_q_redo_store_1_keep", r"qram_store_i8_hl_controlled\(i32 %0, [^\n]*i32 (%\d+)\)\n  call void @cqrt_free\(i32 \1\)",
     "the seed value rail is freed right after the controlled store"),
    ("__cq_q_redo_store_1_keep_ctl", r"qram_store_i8_hl_controlled\(i32 (%\d+),[^\n]*\n  call void @cqrt_and_i1\(i32 %0, i32 %1, i32 \1\)\n"
     r"  call void @cqrt_free\(i32 \1\)", "the _ctl clone's control rail is uncomputed and freed after the store"),
    ("kb_stores", r"cqrt_qram_store_i8_hl_controlled\(i32 %\d+, [^\n]*i32 (%\d+)\)\n  call void @cq_template_xor_i8_hl_unc\(i32 \1",
     "a store under the quantum condition: controlled, its template value uncomputed after it"),
    ("kb_merge", r"cqrt_keep_begin[^$]*qram_load_i8_hl_controlled_unc[^$]*cqrt_keep_end", "the merge load stays controlled"),
    ("kb_merge", r"cqrt_invert_end\(\)\n  %\d+ = call i32 @cqrt_cell_i8", "outside the region: the cell handle (rule 9, 20)"),
    ("kc_overtaken", r"(%\d+) = call i32 @cqrt_keep_i8\(\)\n  call void @cqrt_qram_load_i8_hl_unc\(i32 \1, ",
     "the overtaken copy is the tape's next rail, the load XORed into it"),
    ("kd_callee", r"cqrt_keep_begin\(i32 4\)\n  call void @__cq_q_put_01_b6_keep\(", "the callee is its _keep clone"),
    ("kd_callee", r"cqrt_invert_end\(\)\n[^\n]*\n  call void @__cq_q_put_01_b6\(", "outside the region: the plain clone"),
    ("__cq_q_put_01_b6", r"^(?![\s\S]*cqrt_free)", "outside a region the value rail stays kept (unchanged)"),
    ("ke_loop", r"(%\d+) = call i32 @cqrt_keep_i1\(\)\n  call void @cqrt_copy_i1\(i32 %\d+, i32 \1\)",
     "the kept a_K is a tape rail, its chain XORed in"),
    ("kg_result", r"(%\d+) = call i32 @__cq_q_get_\w+_keep\(i32 %\d+\)\n  (%\d+) = call i32 @cqrt_keep_i8\(\)\n"
     r"  call void @cqrt_copy_i8\(i32 \1, i32 \2\)\n  call void @__cq_q_get_\w+_keep_unc\(i32 \1, [^\n]*\n  call void @cqrt_free\(i32 \1\)",
     "a loading callee's result: copied into a tape rail, zeroed by its twin right after the call (cq-ys54x)"),
    ("__cq_q_take_1_b2_keep", r"(%\d+) = call i32 @cqrt_keep_i8\(\)\n  call void @cqrt_copy_i8\(i32 %\d+, i32 \1\)[\s\S]*ret i32 \1",
     "a _keep clone with no twin copies its result out into a tape rail (cq-ys54x)"),
    ("__cq_q_bump_1_b2_keep", r"(%\d+) = call i32 @cqrt_keep_i8\(\)\n  call void @cqrt_copy_i8\(i32 (%\d+), i32 \1\)\n"
     r"  call void @cqrt_copy_i8\(i32 \1, i32 \2\)\n  call void @cqrt_free\(i32 \2\)\n  ret i32 \1",
     "a rule-6 image a no-twin _keep clone returns is swapped into a tape rail and freed (cq-ys54x)"),
    ("kq_reg", r"cqrt_keep_begin\(i32 19\)\n[^\n]*\n  (%\d+) = call i32 @cqrt_keep_i8\(\)\n  call void @cqrt_qram_load_i8_hl_unc\(i32 \1",
     "a load copy that is freed is a tape rail too: the forward and the cq_invert run take the same rails (cq-ys54x)"),
    ("kf_mem", r"(%\d+) = call i32 @cqrt_keep_i8\(\)\n  call void @cqrt_qram_load_i8_hl_controlled_unc\(i32 \1, ",
     "memcpy's byte copies are tape rails, the controlled load XORed in"),
]
SURFACE = re.compile(r"call [^@]*@(cq_theta_\w+|cq_measure_\w+|cq_phi|__cq_invert_\w+|__cq_tape_\w+)\(|call void asm")
DEF = re.compile(r"^\s*(%[\w.]+) = call i32 @(cqrt_alloc_\w+|cq_template_\w+|cqrt_qram_load_\w+|cqrt_keep_\w+)\(", re.M)


def body(module: str, fn: str) -> str:
    m = re.search(r"^define [^\n]*@" + re.escape(fn) + r"\(.*?^}", module, re.S | re.M)
    return m.group(0) if m else ""


def regions(text: str) -> str:
    """The lines between each cqrt_keep_begin and its cqrt_keep_end, in text order."""
    out, depth = [], 0
    for line in text.splitlines():
        if "@cqrt_keep_end(" in line:
            depth -= 1
        if depth > 0:
            out.append(line)
        if "@cqrt_keep_begin(" in line:
            depth += 1
    return "\n".join(out)


def leftovers(fn_text: str, scope: str, module: str = "") -> list:
    """Rails made in `scope` (part of fn_text) and neither freed, pushed, returned nor read after it (a value the program
    reads after the region: rule 17's register); tape rails freed."""
    bad = []
    inside = set(scope.splitlines())
    rest = "\n".join(l for l in fn_text.splitlines() if l not in inside)
    after = lambda h: re.search(r"[(,] ?i32 " + re.escape(h) + r"\b", rest)
    for h, callee in DEF.findall(scope):
        used = lambda pat: re.search(pat.format(re.escape(h)), fn_text)
        freed = used(r"@cqrt_free\(i32 {}\)")
        if callee.startswith("cqrt_keep_"):
            if freed:
                bad.append(f"{h} (a tape rail) is freed")
            continue
        if not (freed or used(r"@cqrt_push\(i32 {}\)") or used(r"ret i32 {}\b") or used(r"insertvalue [^\n]*i32 {},")
                or after(h)):
            bad.append(f"{h} = {callee}(...) stays allocated")
    # A clone call's i32 result read as a rail (an operand of a cqrt_/cq_template_ call) is freed after its twin, unless
    # the clone is a `_keep` clone with no twin: its result is then a tape rail (cq-ys54x).
    for h, callee in re.findall(r"^\s*(%[\w.]+) = call i32 @(__cq_q_\w+)\(", scope, re.M):
        rail = re.search(r"call [^\n]*@(?:cqrt|cq_template)_\w+\([^\n]*i32 " + re.escape(h) + r"\b", fn_text)
        tape = "_keep" in callee and f"@{callee}_unc(" not in module and "@cqrt_keep_" in body(module, callee)
        if rail and not tape and not re.search(r"@cqrt_free\(i32 " + re.escape(h) + r"\)", fn_text):
            bad.append(f"{h}, a clone result, stays allocated")
    for m in re.finditer(r"call void @cqrt_not_i1\([^\n]*\n\s*call void @cqrt_qram_store", scope):
        bad.append("a store inside rule 8's X bracket")
    return bad


def lower(a, src: Path, dest: Path):
    return subprocess.run([a.opt, f"-load-pass-plugin={a.plugin}", "-passes=cq-lower", "-S", str(src), "-o",
                           str(dest)], capture_output=True, text=True)


def user(o1: Path, lowered: Path, entry: str, *flags: str):
    """cqcheck user (the §6 run against the C program); $CQCHECK_JOBS as cqcheck reads it."""
    return subprocess.run([sys.executable, "-m", "cqcheck", "user", "--o1", str(o1), "--lowered", str(lowered),
                           "--entry", entry, *flags], capture_output=True, text=True, cwd=ROOT / "checker")


def sec6_entry(a, name: str, e: str, out: Path) -> int:
    """The §6 runs of one entry (cqcheck user --tape-clean; RESTORED's report), on its probe lowered into `out`."""
    probe, lowered = PROBES / name, out / name.replace(".O1.ll", ".lowered.ll")
    r = lower(a, probe, lowered)
    if r.returncode != 0:
        print(f"FAIL cq-lower {name}: " + r.stderr.strip())
        return 1
    why = []
    if e in SIX or a.check_all:
        c = user(probe, lowered, e, "--tape-clean")
        if c.returncode != 0 or "PASS" not in c.stdout + c.stderr:
            why.append("cqcheck user: " + (c.stdout + c.stderr).strip()[-2000:])
    if e in RESTORED:
        said = (lambda c: c.stdout + c.stderr)(user(probe, lowered, e, "--tape-clean"))
        diffs = [l for l in said.splitlines() if " differs at " in l]
        if "every one reads 0 at exit on every sample" not in said or not diffs or not all(re.search(RESTORED[e], l) for l in diffs):
            why.append("not restored with a clean tape: " + said.strip()[-2000:])
    print(f"{'ok' if not why else 'FAIL':4} {e} §6" + "".join("\n     " + x for x in why))
    return int(bool(why))


def mutant(a, k: int, out: Path) -> int:
    """MUTANTS[k] of kh_init, rejected by §6 through the memory output."""
    lowered = out / "keep.lowered.ll"
    r = lower(a, PROBES / "keep.O1.ll", lowered)
    if r.returncode != 0:
        print("FAIL cq-lower keep.O1.ll: " + r.stderr.strip())
        return 1
    text = lowered.read_text()
    b = body(text, "kh_init")
    what, old, new = MUTANTS[k]
    m = out / f"keep.mutant{k}.lowered.ll"
    m.write_text(text.replace(b, b.replace(old, new)))
    c = user(PROBES / "keep.O1.ll", m, "kh_init")
    said = c.stdout + c.stderr
    ok = b.count(old) == 1 and c.returncode != 0 and "FAIL" in said and "memory output cell differs" in said
    print(f"{'ok' if ok else 'FAIL':4} mutant kh_init: {what}: rejected" + ("" if ok else "\n     " + said[-2000:]))
    return int(not ok)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--plugin", required="--list" not in sys.argv)
    ap.add_argument("--opt", required="--list" not in sys.argv)
    cqtest.add_args(ap)
    ap.add_argument("--no-check", action="store_true", help="skip the §6 run (cqcheck user per entry of SIX)")
    ap.add_argument("--check-all", action="store_true", help="the §6 run on every entry, kg_result included")
    a = ap.parse_args()
    out = ROOT / "build" / "tests" / "eff-keep" / "out"
    out.mkdir(parents=True, exist_ok=True)
    # the §6 runs are units (a ctest test each: cq_add_unit_tests); the rest is the structural checks (structural)
    units = [] if a.no_check else (
        [(e, lambda name=name, e=e: sec6_entry(a, name, e, cqtest.unit_out(a, out, e)))
         for name, es in CHECKED.items() for e in es if e in SIX or e in RESTORED or a.check_all]
        + [(f"mutant{k}", lambda k=k: mutant(a, k, cqtest.unit_out(a, out, f"mutant{k}"))) for k in range(len(MUTANTS))])
    failures = cqtest.run(a, units, lambda: structural(a, out))
    if a.list:
        return 0
    print("FAIL" if failures else "ok", f"({failures} failing)")
    return 1 if failures else 0


def structural(a, out: Path) -> int:
    """Each entry's markers and leftovers, each keep clone's, and SHAPES, on the probes lowered into `out`."""
    failures = 0
    texts = {}
    for name, entries in CHECKED.items():
        probe = PROBES / name
        lowered = out / name.replace(".O1.ll", ".lowered.ll")
        r = lower(a, probe, lowered)
        if r.returncode != 0:
            failures += 1
            print(f"FAIL cq-lower {name}: " + r.stderr.strip())
            continue
        v = subprocess.run([a.opt, f"-load-pass-plugin={a.plugin}", "-passes=cq-verify", "-disable-output",
                            str(lowered)], capture_output=True, text=True)
        if v.returncode != 0:
            failures += 1
            print(f"FAIL cq-verify {name}: " + v.stderr.strip())
            continue
        text = lowered.read_text()
        texts[name] = text
        src = probe.read_text()
        for e in entries:
            b, s = body(text, e), body(src, e)
            why = []
            if not b:
                why.append("no lowered body")
            if SURFACE.search(b):
                why.append("a CQ.h surface call or an asm fence is left")
            for kind in ("begin", "end"):
                if b.count(f"@cqrt_keep_{kind}(") != s.count(f"@__cq_tape_{kind}("):
                    why.append(f"the cqrt_keep_{kind} calls are not the entry's markers")
            why += leftovers(b, regions(b), text)
            failures += bool(why)
            print(f"{'ok' if not why else 'FAIL':4} {e}" + "".join("\n     " + x for x in why))
        for fn in re.findall(r"^define [^\n]*@(__cq_q_\w+_keep(?:_ctl)?)\(", text, re.M):
            why = leftovers(body(text, fn), body(text, fn))
            failures += bool(why)
            print(f"{'ok' if not why else 'FAIL':4} {fn}" + "".join("\n     " + x for x in why))
    allText = "\n".join(texts.values())
    for fn, pat, what in SHAPES:
        ok = bool(re.search(pat, body(allText, fn)))
        failures += not ok
        print(f"{'ok' if ok else 'FAIL':4} {fn}: {what}")
    return failures


if __name__ == "__main__":
    sys.exit(main())
