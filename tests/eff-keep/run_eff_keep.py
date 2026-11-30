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
The §6 run (`--check`: python3 -m cqcheck user per entry) is off by default: the evaluator does not implement
cqrt_keep_* yet. Outputs go to build/tests/eff-keep/out/.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROBES = Path(__file__).parent / "probes"
CHECKED = {"kept_store_undo.O1.ll": ["main"],
           "keep.O1.ll": ["ka_store", "ka_xor", "kb_stores", "kb_merge", "kc_overtaken", "kd_callee", "ke_loop",
                          "ke_addr", "kf_mem", "kg_result", "kh_loadstore", "ki_paths", "kj_addrload", "kk_classloop",
                          "kl_rec", "km_merge", "kn_notwin", "ko_loopcall", "kp_memmove", "kq_reg", "kr_image"],
           "walk.O1.ll": ["w_fwd_undo", "w_fwd", "w_two_tapes", "w_nested"]}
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


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--plugin", required=True)
    ap.add_argument("--opt", required=True)
    ap.add_argument("--check", action="store_true", help="also run cqcheck user per entry (needs cqrt_keep_* in the evaluator)")
    a = ap.parse_args()
    out = ROOT / "build" / "tests" / "eff-keep" / "out"
    out.mkdir(parents=True, exist_ok=True)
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
            if a.check:
                c = subprocess.run([sys.executable, "-m", "cqcheck", "user", "--o1", str(probe), "--lowered",
                                    str(lowered), "--entry", e], capture_output=True, text=True, cwd=ROOT / "checker")
                if c.returncode != 0 or "PASS" not in c.stdout + c.stderr:
                    why.append("cqcheck user: " + (c.stdout + c.stderr).strip()[-2000:])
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
    print("FAIL" if failures else "ok", f"({failures} failing)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
