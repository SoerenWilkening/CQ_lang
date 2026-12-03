#!/usr/bin/env python3
"""tests/eff-invert (cq-w1-eff-invert, cq-4593): rule 17 probes through the real cq-lower plugin.

Rule 17 (CQ_spec f684858) is the run-time pair cqrt_invert_begin()/cqrt_invert_end() (CR §1.3, BACKEND_ABI
1.13): the bracketed code is lowered as anywhere else and the backend reverses and inverts the gates recorded
between the two calls. For each probe file in CHECKED it checks, and fails on:
  - cq-lower (with its built-in structural verifier) exits 0, and plain cq-verify accepts the output;
  - no CQ.h surface call and no asm fence is left in any entry, and every __cq_invert_begin/_end of the
    entry's .O1.ll became one cqrt_invert_begin/_end call;
  - no _adj clone exists (§1.4: retired);
  - every entry is §6-equal to its own C program (`python3 -m cqcheck user`: the evaluator records the gates
    of a region and replays them reversed and inverted at its end; the C oracle reads the region's sites
    reversed with their angles negated).
The probes cover a flat region, quantum arms, nesting, regions around and between calls, classical branches
and loops in a region, clone calls (with phases, several returns, rotating a register a region template
reads: clone_rot), seeds a region prepares,
a quantum arm under a classical guard (guard), clone calls and region code sharing memory (mem_clone_*), a bus store
and an effect entry as flush points, the in-place form and a load un-copied inside a region (invert_mem, rule 17 Memory),
and a region whose value is read after it (region_output: the rail outlives the region, rule 17), and a
measurement inside a region (invert_measure: the backend flushes the gates before it forward; invert_flush: a template
made before it and read after it is uncomputed before it and made again after it).
Markers in quantum arms (CR rule 17, 2026-11-02, cq-asfn; CQ.h makes them noduplicate): dup_begin and dup_end
(the shapes -O1 made by duplicating a marker before the attribute, now one marker in the join), invert_arm (a
pair in one arm; a begin in an arm with its end after the join; an end in an arm with its begin before the
branch; a begin in a nested arm).
The examples' acceptance is `python3 -m cqcheck run 44 61 126 --oracle both` (cq-4593).
Outputs go to build/tests/eff-invert/out/.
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
CHECKED = {"invert.O1.ll": ["p_flat", "p_arms", "p_nest", "p_around", "p_two"],
           "invert2.O1.ll": ["p_inplace", "p_cbr", "p_reg", "p_cswitch"],
           "invert_loop.O1.ll": ["p_cloop"],
           "invert_adj.O1.ll": ["p_adj"],
           "invert_barrier.O1.ll": ["p_barrier"],
           "invert_seed.O1.ll": ["p_seedin", "p_seedtrip", "p_seedarm"],
           "invert_ret.O1.ll": ["p_adjret"],
           "invert_retq.O1.ll": ["p_adjretq"],
           "invert_calls.O1.ll": ["p_between", "p_nested"],
           "clone_rot.O1.ll": ["p12"],
           "invert_measure.O1.ll": ["p_meas"],
           "invert_flush.O1.ll": ["p_flush"],
           # cq-ncv3h: a loop's reverse read by a predicate before the region is placed before its begin (the evaluator's
           # invert_unc_outside rejects an _unc of a pre-region rail inside the region)
           "invert_cleanup.O1.ll": ["p_cleanup"],
           "loop_flush.O1.ll": ["lf_meas", "lf_pre", "lf_k", "lf_c3"],   # cq-1zt6z; lf_k, lf_c3 (a trip under a trip predicate): owed, FAIL
           "guard.O1.ll": ["p_guard"],
           "mem_clone_global.O1.ll": ["i12"],
           "mem_clone_pair.O1.ll": ["i11"],
           "mem_clone_qrom.O1.ll": ["i10"],
           "invert_mem.O1.ll": ["p_store_flush", "p_inplace_cell", "p_load_inside", "p_effect_flush"],
           "region_output.O1.ll": ["p_out"],
           "region_view.O1.ll": ["p_view"],   # cq-82krl
           "region_load.O1.ll": ["rld_plain", "rld_store"],   # cq-xdp8z: a load read after the end is made again there
           "region_fwd.O1.ll": ["rf_fwd", "rf_call"],   # cq-osn64
           "region_inplace.O1.ll": ["rinp_sub", "rinp_old", "rinp_two", "rinp_tmpl", "rinp_meas", "rinp_arm", "rinp_qarm",
                                    "rinp_nest", "rinp_unc"],   # rule 17 registers (owner 2026-11-26)
           # Rule 17 M2a: a register updated in a classically bounded loop of a region. rl_cross's operand reads the
           # previous trip's register (no in-place form, forward). rl_carried: rule 10 through a view in a rolled loop, the
           # carried bit a view of its rail rotated in place (cq-ng1no).
           "region_operand.O1.ll": ["rop_xor", "rop_bfirst", "rop_add"],   # cq-unjzy: the operand read after the end
           "invert_bool_cell.O1.ll": ["ibc_width"],   # cq-8dhs6: xor_i1 of _Bool cells reads an i8 load's low bit
           # cq-8dhs6: KEPT_ONLY_BEHIND_D below; cq-stohd: the C oracle's F^-1(s) walks the orbit of s (MUTANTS below)
           "invert_kept_cell.O1.ll": ["ikc_fwd", "ikc_load"],
           # cq-ghz2x: a trip's plain load copy of a cell is un-copied in its trip (NO_DEFERRED_UNCOPY below). ilc_hfg is
           # owed to the §6 run: the C oracle counts two flush points in its region where m meets a list value
           "invert_loop_cells.O1.ll": ["ilc_heg"],
           # cq-ng1no: SSA registers a rolled loop in the region updates in place (REGION_IN_PLACE below). ilr_view's §6 run
           # is owed to the forward prep after the end (outside a region: rule 10 through a view in a rolled loop, CR §8)
           "invert_loop_regs.O1.ll": ["ilr_i1"],
           # cq-ghz2x n5 (rule 5 Same cell with Distinct cells): icp_same, two fields of one base carried as header phis, each
           # a cell chain (CELL_CHAINS below); icp_two (two base pointers) as written. Owed to the C oracle's region inverse
           # (the state simulator gives the identity on every basis input): icp_same (cq-3wln1), icp_over (overlapping
           # ranges, as written: an oracle-side violation)
           "invert_cell_pair.O1.ll": ["icp_two"],
           "region_loop.O1.ll": ["rl_grover", "rl_acc", "rl_carried", "rl_cross", "rk_acc", "rc3_acc", "rk_grover"],   # M2b: rk_* (K-loop), rc3_acc (case 3)
           "region_loops.O1.ll": ["rls_two", "rls_three", "rls_phase"],   # cq-lonzp, cq-lrn88: several rolled loops in one region
           "region_lineloop.O1.ll": ["rll_line"],   # cq-xdp8z: a straight-line update whose image a region loop carries
           "region_template_register.O1.ll": ["rtr_xor", "rlc_lut"],   # cq-1474g, cq-xdp8z (lut3_8_iter)
           "region_lut_form.O1.ll": ["rlf_form"],   # cq-xdp8z: a form's value read after the end is loaded again
           "region_cell_theta.O1.ll": ["rct_bool", "rct_add", "rct_read", "rct_lookup"],   # cq-yv1ju, cq-qtt8g
           # cq-94wsz: a region's store of a controlled rotation's phi. roi_two (two regions) is owed: as main() it passes
           # --cq-check (tests/eff-invert/owed/region_one_item_two_regions.c), as this function rem is off on most samples
           "region_one_item.O1.ll": ["roi_one"],
           "invert_chain.O1.ll": ["inv_chain"],   # cq-avqv3: a table twin undoes a rule 6 chain readers first
           "dup_begin.O1.ll": ["p_dup"],
           "dup_end.O1.ll": ["p_dupend"],
           "invert_arm.O1.ll": ["p_armpair", "p_armbegin", "p_armend", "p_armnest"]}
# cq-8dhs6 (rule 5 Readers): in these functions' lowered bodies every bus store lies in the arm d = 0 of a disjointness
# test (`and i1` of two `icmp uge`); the arm d = 1 is the in-place form. A kept store on the path d = 1 runs forward
# inside a cq_invert region and leaves garbage; the §6 checker misses it on ikc_load (it runs basis states).
KEPT_ONLY_BEHIND_D = {"invert_kept_cell.O1.ll": re.compile(r"@(?:fwd|load|__cq_q_(?:fwd|load)_\w+)\(")}
# cq-stohd: the oracle is not vacuous. (probe, entry, the region's callee, a line of its lowered body): the region calls
# a copy of the callee without that in-place update (ikc_load: `left ^= pick`), the forward call keeps the original, so
# the lowered program is F(G^-1(s)) != s where pick is 1; `cqcheck user` must FAIL.
MUTANTS = [("invert_kept_cell.O1.ll", "ikc_load", "load", re.compile(r"\n  call void @cqrt_copy_i1\(i32 %\d+, i32 %\d+\)"))]
# cq-ghz2x (rule 5 sentence 1 with rules 14, 17): in these clones each trip rotates a _Bool cell and updates cells, so a load
# copy un-copied by the reverse loop (a block that pops) is overtaken by a later trip's change: entangled garbage inside a
# cq_invert region. Every load copy (and every template that reads one) is undone in its own trip.
NO_DEFERRED_UNCOPY = {"invert_loop_cells.O1.ll": re.compile(r"@__cq_q_(?:hfg|heg)\w*\(")}
# cq-ng1no (CR rule 17 Registers, rolled loop): in these entries the region's loop updates the registers m and pick in
# place every trip: between cqrt_invert_begin and cqrt_invert_end nothing but the come-from index is pushed, nothing is
# allocated (no fresh carried rail, no copy-out kept past the end), and pick's bool xor is the gate copy_i1.
REGION_IN_PLACE = {"invert_loop_regs.O1.ll": ["ilr_i1", "ilr_view"]}
# cq-ghz2x n5 (CR rule 5 Same cell, Distinct cells): in these functions both fields are cell chains updated in place every
# trip: no bus store (a kept store per trip) and nothing but the come-from index pushed (no carried rail).
CELL_CHAINS = {"invert_cell_pair.O1.ll": ["same"]}
SURFACE = re.compile(r"call [^@]*@(cq_theta_\w+|cq_measure_\w+|cq_phi|__cq_invert_\w+)\(|call void asm")
ERRORS = {}
MARKER = re.compile(r"call void @(?:__cq|cqrt)_invert_(begin|end)\(")


def body(module: str, fn: str) -> str:
    m = re.search(r"^define [^\n]*@" + re.escape(fn) + r"\(.*?^}", module, re.S | re.M)
    return m.group(0) if m else ""


def stores_outside_d(fn_text: str) -> list:
    """The labels of blocks holding a cqrt_qram_store_ not reached only from the false edge of a d test."""
    blocks = re.split(r"\n(?=\d+:)", fn_text)
    label = lambda b: m.group(1) if (m := re.match(r"(\d+):", b)) else "entry"
    defs = dict(re.findall(r"(%[\w.]+) = (.*)", fn_text))
    def is_d(c):   # an and-tree of `icmp uge` (several changes: the AND of their tests)
        m = re.match(r"and i1 (%[\w.]+), (%[\w.]+)", defs.get(c, ""))
        return bool(m) and all(defs.get(x, "").startswith("icmp uge") or is_d(x) for x in m.groups())
    bad = []
    for b in blocks:
        if "@cqrt_qram_store_" not in b:
            continue
        me = label(b)
        preds = [p for p in blocks if re.search(r"\bbr .*label %" + me + r"\b", p)]
        ok = len(preds) == 1 and any(is_d(c) and f == me for c, f in
                                     re.findall(r"br i1 (%[\w.]+), label %\d+, label %(\d+)", preds[0]))
        if not ok:
            bad.append(me)
    return bad


def lower(a, src: Path, dest: Path):
    return subprocess.run([a.opt, f"-load-pass-plugin={a.plugin}", "-passes=cq-lower", "-S", str(src), "-o",
                           str(dest)], capture_output=True, text=True)


def lowered(a, name: str, d: Path, memo={}):
    """The lowering of probe `name` into `d` (cq-lower and plain cq-verify), memoized: (text, None) or (None, failure)."""
    if (name, d) not in memo:
        dest = d / name.replace(".O1.ll", ".lowered.ll")
        r = lower(a, PROBES / name, dest)
        if r.returncode != 0:
            memo[name, d] = None, f"FAIL cq-lower {name}: " + r.stderr.strip()
        else:
            v = subprocess.run([a.opt, f"-load-pass-plugin={a.plugin}", "-passes=cq-verify", "-disable-output",
                                str(dest)], capture_output=True, text=True)
            memo[name, d] = (None, f"FAIL cq-verify {name}: " + v.stderr.strip()) if v.returncode != 0 else \
                (dest.read_text(), None)
    return memo[name, d]


def check_entry(a, name: str, e: str, d: Path) -> int:
    text, err = lowered(a, name, d)
    if err:
        print(err)
        return 1
    probe = PROBES / name
    b = body(text, e)
    why = []
    if not b:
        why.append("no lowered body")
    if SURFACE.search(b):
        why.append("a CQ.h surface call or an asm fence is left")
    if sorted(MARKER.findall(b)) != sorted(MARKER.findall(body(probe.read_text(), e))):
        why.append("the cqrt_invert_begin/_end calls are not the entry's markers")
    c = subprocess.run([sys.executable, "-m", "cqcheck", "user", "--o1", str(probe), "--lowered",
                        str(d / name.replace(".O1.ll", ".lowered.ll")), "--entry", e, *cqtest.light()],
                       capture_output=True, text=True,
                       cwd=ROOT / "checker")
    if c.returncode != 0 or "PASS" not in c.stdout + c.stderr:
        why.append("cqcheck user: " + (c.stdout + c.stderr).strip()[-2000:])
    print(f"{'ok' if not why else 'FAIL':4} {e}" + "".join("\n     " + x for x in why))
    return bool(why)


def check_mutant(a, name: str, e: str, fn: str, line, d: Path) -> int:
    text, err = lowered(a, name, d)
    if err:
        print(err)
        return 1
    f, entry = body(text, fn), body(text, e)
    mut_f = line.sub("", f.replace(f"@{fn}(", f"@{fn}_mut(", 1), count=1)
    mut_e = entry.replace(f"call fastcc void @{fn}(", f"call fastcc void @{fn}_mut(", 1)
    why = [] if mut_f != f.replace(f"@{fn}(", f"@{fn}_mut(", 1) and mut_e != entry else ["the mutation did not apply"]
    mutant = d / f"mutant_{e}.lowered.ll"
    mutant.write_text(text.replace(entry, mut_e) + "\n" + mut_f + "\n")
    c = subprocess.run([sys.executable, "-m", "cqcheck", "user", "--o1", str(PROBES / name), "--lowered", str(mutant),
                        "--entry", e, *cqtest.light()], capture_output=True, text=True, cwd=ROOT / "checker")
    if "FAIL: the lowered program differs" not in c.stdout + c.stderr:
        why.append("cqcheck user does not reject it: " + (c.stdout + c.stderr).strip()[-1000:])
    print(f"{'ok' if not why else 'FAIL':4} mutant {e} (rejected)" + "".join("\n     " + x for x in why))
    return bool(why)


def check_files(a, out: Path) -> int:
    """The checks that are not one entry's: ERRORS, each probe's lowering, and the whole-module shape checks."""
    failures = 0
    for name, text in ERRORS.items():
        r = lower(a, PROBES / name, out / ("err_" + name))
        ok = r.returncode != 0 and text in r.stderr
        failures += not ok
        print(f"{'ok' if ok else 'FAIL':4} {name}" + ("" if ok else "\n     expected: " + text + "\n     got: " +
                                                        (r.stderr.strip() or "exit 0")))
    for name in CHECKED:
        text, err = lowered(a, name, out)
        if err:
            failures += 1
            print(err)
            continue
        if re.search(r"@__cq_q_\w*_adj\b", text):
            failures += 1
            print(f"FAIL {name}: an _adj clone (retired, CR §1.4)")
        if name in KEPT_ONLY_BEHIND_D:
            fns = re.findall(r"^define [^\n]*?(@[\w.]+)\(", text, re.M)
            fns = [f for f in fns if KEPT_ONLY_BEHIND_D[name].match(f + "(")]
            bad = {f: stores_outside_d(body(text, f[1:])) for f in fns}
            bad = {f: b for f, b in bad.items() if b}
            failures += bool(bad) or not fns
            print(f"{'ok' if fns and not bad else 'FAIL':4} {name}: kept stores only behind d" +
                  ("" if fns else " (no function matched)") + "".join(f"\n     {f}: blocks {b}" for f, b in bad.items()))
        if name in NO_DEFERRED_UNCOPY:
            fns = [f for f in re.findall(r"^define [^\n]*?(@[\w.]+)\(", text, re.M)
                   if NO_DEFERRED_UNCOPY[name].match(f + "(")]
            bad = [f for f in fns if any("@cqrt_pop" in blk and re.search(r"@cqrt_qram_load_\w*_unc\(", blk)
                                         for blk in re.split(r"\n(?=\d+:)", body(text, f[1:])))]
            failures += bool(bad) or not fns
            print(f"{'ok' if fns and not bad else 'FAIL':4} {name}: no load copy un-copied by a reverse loop" +
                  ("" if fns else " (no function matched)") + "".join(f"\n     {f}" for f in bad))
        for f in CELL_CHAINS.get(name, []):
            b = body(text, f)
            why = [w for w, bad in (("no lowered body", not b), ("a bus store", "@cqrt_qram_store_" in b),
                                    ("a rail pushed per trip", re.search(r"@cqrt_push\(i32 %(?!from)", b))) if bad]
            failures += bool(why)
            print(f"{'ok' if not why else 'FAIL':4} {f}: both fields cell chains" + "".join("\n     " + x for x in why))
        for e in REGION_IN_PLACE.get(name, []):
            if a.entry and e not in a.entry:
                continue
            m = re.search(r"call void @cqrt_invert_begin\(\)(.*?)call void @cqrt_invert_end\(\)", body(text, e), re.S)
            region = m.group(1) if m else ""
            why = [w for w, bad in (("no region", not m),
                                    ("a rail pushed per trip", re.search(r"@cqrt_push\(i32 %(?!from)", region)),
                                    ("a rail allocated (a carried rail or a copy-out)", "@cqrt_alloc_" in region),
                                    ("no copy_i1 gate (pick's bool xor)", "@cqrt_copy_i1(" not in region)) if bad]
            failures += bool(why)
            print(f"{'ok' if not why else 'FAIL':4} {e}: registers updated in place in the region's loop" +
                  "".join("\n     " + x for x in why))
    return failures


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--plugin", required="--list" not in sys.argv)
    ap.add_argument("--opt", required="--list" not in sys.argv)
    ap.add_argument("--entry", action="append", help="check only these entries")
    cqtest.add_args(ap)
    a = ap.parse_args()
    out = ROOT / "build" / "tests" / "eff-invert" / "out"
    out.mkdir(parents=True, exist_ok=True)
    units = []
    for name, entries in CHECKED.items():
        for e in entries:
            if a.entry and e not in a.entry:
                continue
            k = name.replace(".O1.ll", "") + ":" + e
            units.append((k, lambda name=name, e=e, k=k: check_entry(a, name, e, cqtest.unit_out(a, out, k))))
    for name, e, fn, line in MUTANTS:
        if a.entry and e not in a.entry:
            continue
        k = "mutant:" + e
        units.append((k, lambda name=name, e=e, fn=fn, line=line, k=k:
                      check_mutant(a, name, e, fn, line, cqtest.unit_out(a, out, k))))
    failures = cqtest.run(a, units, lambda: check_files(a, out))
    if a.list:
        return 0
    print("FAIL" if failures else "ok", f"({failures} failing)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
