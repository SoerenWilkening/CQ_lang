#!/usr/bin/env python3
"""tests/uncompute probes (cq-lshe, owner 2026-11-02 no stops): small programs through the real cq-lower plugin.

Each case names a probe (probes/<name>.O1.ll, clang -O1 of probes/<name>.c), its entry, extra opt flags and
what it must give:
  - "pass": cq-lower exits 0, plain cq-verify accepts the output, every regex in `match` occurs in the
    lowered module, and the entry is §6-equal to its own C program (`python3 -m cqcheck user`, the C oracle);
Outputs go to build/tests/uncompute/out/.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cqtest  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
PROBES = Path(__file__).parent / "probes"

# (probe, entry, opt flags, expectation, regexes the lowered module must contain)
CASES = [
    # cq-dw87k (rule 6): y' with a clean-up guarded on one classical arm keeps its plain item on the other paths, which reads y: y is not
    # cleaned from y' (was: use-after-free on a phi incoming, since 8370d05).
    ("rule6_guarded_garbage_q", "e", [], "pass", []),
    ("rule6_guarded_garbage_xor", "e", [], "pass", []),
    ("rule6_guarded_garbage_two", "e", [], "pass", []),
    # cq-nbtxu (rule 6, both operands dead): a classical choice between updates of the same two rails: one is cleaned, the other kept.
    ("rule6_sel_sub_add", "e", [], "pass", []),
    ("rule6_sel_rsub_add", "e", [], "pass", []),
    ("rule6_merge_sub_xor", "e", [], "pass", []),
    ("rule6_merge_chain", "e", [], "pass", []),
    ("rule6_merge_three", "e", [], "pass", []),
    # cq-2p9g (rule 6, composite update): x cleaned from c = x + k, then c's update reads garbage computed from x: c is
    # cleaned from the new image and x against the composite update (g3: not a bijection, x kept; g3a: 3x + k, cleaned).
    # Was: 'cyclic uncompute dependency through rule 6'.
    ("rule6_superseded_image", "g3", [], "pass", []),
    ("rule6_superseded_image", "g3a", [], "pass", [r"call i32 @cq_template_mul_i32_hl\(i32 %[0-9a-z.]+, i32 -1431655765\)"]),
    # CR rule 9: a kept classical select over two garbage arms keeps the chosen arm and cleans the other under
    # the select's condition (was: 'a kept role on a classical select over handles').
    ("kept_merge", "ks", [], "pass", [r"br i1 %cq\.not"]),
    # CR rule 2 (2026-11-02, cq-29ej: collapse is static; §1.3 a measured rail is never freed): a rail measured on
    # some classical paths only is lowered as unmeasured and the measurement reads a kept basis copy (cq-4lqy;
    # was: 'a rail measured on some paths only, ...'). pm_join and pm_loop: the C oracle's collapse is static too (cq-ndtt).
    ("partial_measure", "pm_ret", [], "pass", [r"call void @cqrt_copy_i32"]),
    ("partial_measure", "pm_join", [], "pass", [r"call void @cqrt_copy_i32"]),
    ("partial_measure", "pm_loop", [], "pass", [r"call void @cqrt_copy_i32"]),
    # CR §0, rule 5, §1.1 (cq-4lqy): a gate through a slot cell that may name an operand rail of pending garbage is
    # decided at run time by comparing handles (was: 'awaiting owner ruling: ... a gate through a slot cell').
    # ah_loop fails §6 with a leaked i1 rail: bead cq-asp1 (suspected mem-slots, a register cell copy overwritten).
    # CR rule 18 twin point (cq-4lqy): a live result of a clone call is copied out before the twin (was: 'a call
    # whose results are partly kept').
    ("copy_out", "co", [], "pass", [r"call void @__cq_q_two_1_unc"]),
    # CR rules 5 (sentence 3), 14: rails kept-stored in or around a loop (cq-mmdf3, cq-gr5vw, cq-ii0vf).
    *[("stored_loops", e, [], "pass", []) for e in (
        "sl_each", "sl_each_rot", "sl_each_meas", "sl_phi", "sl_walk", "sl_before", "sl_after", "sl_in", "sl_guard",
        "sl_trip", "sl_acc", "sl_phi_some", "sl_kloop", "sl_arm", "sl_arm_false",
        "sl_exit", "sl_exit_zero", "sl_exit_both", "sl_exit_twice", "sl_exit_nested", "sl_exit_kloop")],
    # CR §1.3 (cq-4lqy): a POP kept on some paths keeps the earlier POPs and the bus on the same paths.
    # kp, kq (a measured merge whose arm t is measured again as t * 7): rule 2's collapse is per value (cq-g72r, cq-ndtt):
    # measuring the merge does not collapse t, so t * 7 is a measurement on every path on both sides.
    ("kept_merge", "kp", [], "pass", []),
    ("kept_merge", "kq", [], "pass", []),
    # cq-8qs3j (CR rules 6, 14): b's clean-up through s + b reads the exit s of a loop whose deferred reverse reads b: the
    # clean-up gives way (was: 'cyclic uncompute dependency through rule 6').
    ("rule6_deferred_loop", "nob2", [], "pass", []),
    # cq-j9bvd (CR rules 9, 14): a case-3 loop with two classical exit tests cleans its pre-loop templates; the run flag's
    # walk enters the trip cycle through a single-predecessor block (was: x < i's pre-loop template leaked).
    ("loop_two_exits", "two_exits", [], "pass", []),
    # cq-a24ig (CR rules 6, 14, 27 "Cutoff", owner ruling Q2): a by-name helper's K-loop cut at the received K; the items
    # cleaned at the return under one run flag share the flag and one block (SIZE_BOUNDS).
    ("kcut_items", "kc", [], "pass", []),
    # cq-9kcq (CR rules 2, 14 case 2): a K-loop's exit value rotated and measured after the loop: the deferred reverse's
    # copy-out lands in an exit block that holds the rotation.
    ("rolled_exit_copy", "rx", [], "pass", []),
    # cq-9kcq (CR rules 6, 14 case 2): a rolled trip that branches classically after a bijective update of a carried rail
    # (was: 'mirror would free ... while a rail outside the scope still reads it').
    ("rolled_r6_branch", "rb", [], "pass", []),
    # cq-esiw9 (CR rules 5, 6): an arm-local rail's clean-up at the return reads a rail defined later on every path of the
    # same arm (was: it gave way to the rail's own _unc, which read a rail already freed). Since b6fde56f1 (cq-2h7xa) y + 7
    # is rule 6's in-place gate on y's rail, so no clean-up of y remains.
    ("rule6_arm_exit", "ae", [], "pass", [r"call void @cqrt_addc_i64\(i32 %[0-9]+, i64 7\)"]),
]

# cq-a24ig: probe -> (regex, most occurrences in the lowered module). kcut_items at ab02e1db: 300 run phis and 152 item
# blocks (each item of a received-K cut loop, then K static trip copies, minted its own run phis over every copy, in a
# block of its own); 24 and 24 with the flags shared.
SIZE_BOUNDS = {
    "kcut_items": [(r"(?m)^  %[\w.]+ = phi i1 ", 60), (r"(?m)^[\w.]*\.cq\.arm\d*:", 60)],
}


def check_case(a, case, out: Path) -> int:
    probe, entry, flags, expect, match = case
    src = PROBES / (probe + ".O1.ll")
    lowered = out / (probe + "." + entry + ".lowered.ll")
    r = subprocess.run([a.opt, f"-load-pass-plugin={a.plugin}", "-passes=cq-lower", *flags, "-S", str(src),
                        "-o", str(lowered)], capture_output=True, text=True)
    why = []
    if r.returncode != 0:
        why.append("cq-lower: " + r.stderr.strip()[:400])
    else:
        v = subprocess.run([a.opt, f"-load-pass-plugin={a.plugin}", "-passes=cq-verify", "-disable-output",
                            str(lowered)], capture_output=True, text=True)
        if v.returncode != 0:
            why.append("cq-verify: " + v.stderr.strip()[:400])
        text = lowered.read_text()
        for m in match:
            if not re.search(m, text):
                why.append("no match for " + m)
        for m, most in SIZE_BOUNDS.get(probe, []):
            if (n := len(re.findall(m, text))) > most:
                why.append(f"{n} matches of {m}, at most {most}")
        c = subprocess.CompletedProcess([], 0, "PASS", "") if expect == "lower" else subprocess.run(
            [sys.executable, "-m", "cqcheck", "user", "--o1", str(src), "--lowered", str(lowered),
             "--entry", entry, *cqtest.light()], capture_output=True, text=True, cwd=ROOT / "checker")
        if c.returncode != 0 or "PASS" not in c.stdout + c.stderr:
            why.append("§6 against the C program: " + ((c.stdout + c.stderr).strip().splitlines() or ["?"])[-1])
    print(("FAIL " if why else "ok   ") + probe + ":" + entry + ("" if not why else ": " + "; ".join(why)))
    return bool(why)


def unit_keys():
    """(key, case) per case: probe:entry, and #n after the first of a repeated pair."""
    seen, out = {}, []
    for c in CASES:
        k = c[0] + ":" + c[1]
        seen[k] = seen.get(k, 0) + 1
        out.append((k if seen[k] == 1 else f"{k}#{seen[k]}", c))
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--plugin", required="--list" not in sys.argv)
    ap.add_argument("--opt", required="--list" not in sys.argv)
    ap.add_argument("--case", action="append", help="run only these probes")
    cqtest.add_args(ap)
    a = ap.parse_args()
    out = ROOT / "build" / "tests" / "uncompute" / "out"
    out.mkdir(parents=True, exist_ok=True)
    units = [(k, lambda c=c, k=k: check_case(a, c, cqtest.unit_out(a, out, k)))
             for k, c in unit_keys() if not a.case or c[0] in a.case]
    failures = cqtest.run(a, units)
    if a.list:
        return 0
    print("FAILED" if failures else "ok")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
