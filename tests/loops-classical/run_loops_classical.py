#!/usr/bin/env python3
"""tests/loops-classical (cq-w1-loops-classical): the module's probes through the real plugin.

For probes/loops.O1.ll (and slots.O1.ll, rule6.O1.ll) it checks, and fails on:
  - cq-lower (with its built-in structural verifier) exits 0, and plain cq-verify accepts the output;
  - no CQ.h surface call is left; every entry with a loop pushes and pops (the reverse ran);
  - every entry is §6-equal to its own C program (`python3 -m cqcheck user`, the C oracle).
For rule6.O1.ll it also checks the kept rails at trip counts 2 and 3 (cq-b13w, CR rule 6 on carried values), and
for deferred.O1.ll likewise (cq-fx3s, cq-aqbw: the reverse loop deferred after the exit values' readers keeps no
which-path or garbage rail), and for measured_some.O1.ll likewise (cq-8lf8: a computed rail measured on an early
return only is not left as garbage on the loop path), and for memkeep.O1.ll on every sample (cq-djnk, cq-9o04: no
entangled rail of a loop that writes memory is left unmeasured at exit).
The owned examples' acceptance is `python3 -m cqcheck run <examples> --oracle both` (the bead).
Outputs go to build/tests/loops-classical/out/.
"""
import argparse
import concurrent.futures
import os
import re
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import cqtest  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
PROBES = Path(__file__).parent / "probes"
PROBE = PROBES / "loops.O1.ll"
# cq-sujx: rule 20 slot cells loaded and stored per trip (58, 60 shapes).
SLOT_PROBE = PROBES / "slots.O1.ll"
SLOT_ENTRIES = ["s_reg", "s_qft", "s_int"]
# Shapes once stopped on (the text names the old stop); now each entry is §6-checked (owner ruling 2026-11-05).
FATAL = [(PROBES / "slots_fatal_crossgate.O1.ll", "loops-classical: a non-diagonal gate in a classically bounded loop on a rail"),
         # cq-vqid: a record deferred to the reverse loop reads a rail rotated later in the same trip.
         (PROBES / "fatal_undoneread.O1.ll", "loops-classical: a non-diagonal gate in a classically bounded loop on a rail that a "
          "record undone by the reverse loop reads"),
         # cq-pkjc: a quantum arm's classical conjunct (select(i != 0, q[i], false)) the trip does not establish.
         (PROBES / "fatal_armguard.O1.ll", "loops-classical: a block of a classically bounded loop body whose classical guard "
          "(rule 8: the classical factor of its predicate"),
         # cq-djnk (review loopscl-h2 p31, p30): a measured load reads one cell after the loop; the other instances the
         # loop stores are garbage (keeping the whole object leaked them).
         (PROBES / "fatal_keep_partial.O1.ll", "mem-slots: a rail a classically bounded loop stores into a slot "
          "cell is kept because a measured load after the loop may read it, but another write"),
         (PROBES / "fatal_keep_partial_ry.O1.ll", "mem-slots: a rail a classically bounded loop stores into a "
          "slot cell is kept because a measured load after the loop may read it, but another write"),
         # cq-9o04 (review loopscl-h2 p29): an Ry the reverse loop must precede, then a read of the QRAM it pops.
         (PROBES / "fatal_qram_barrier.O1.ll", "uncompute: a non-diagonal gate or an in-place write on a rail the "
          "deferred rule-14 reverse loop reads"),
         # cq-igqp: a carried register rotated in the trip on some paths only (its initial rail must be kept on the
         # others' complement), a record before the loop undone after it against the rotated initial rail, the
         # initial value read after the loop, a rotated seed of the loop.
         (PROBES / "fatal_carried_arm.O1.ll", "uncompute: a non-diagonal gate on some paths only precedes the "
          "resolution of an unchosen arm of a kept merged handle"),
         (PROBES / "fatal_carried_read.O1.ll", "uncompute: a barrier in another block lies between a rail and its "
          "uncompute"),
         (PROBES / "fatal_carried_sunk.O1.ll", "spine: %4, bound to the rail cq_theta rotates in place (a rail its "
          "operand's phi may name), is read after the rotation"),
         # cq-w3cd: a classical region nested in one quantum arm of a trip must rejoin before the other arm's code.
         (PROBES / "fatal_rejoin.O1.ll", "loops-classical: a classical branch nested in a quantum arm of a trip whose "
          "region does not close at one join")]
# cq-b13w: CR rule 6 on carried values. Each entry's last parameter is the trip count; the kept rails (role, width)
# at n = 2 and n = 3 must be exactly the straight-line rule 6 multiset below.
RULE6_PROBE = PROBES / "rule6.O1.ll"
RULE6 = {"r_b3": [("frozen", "i32"), ("measured", "i32")],
         "r_c2": [("measured", "i32")],
         "r_sub": [("frozen", "i32"), ("measured", "i32")],
         "r_live": [("frozen", "i32"), ("measured", "i32"), ("measured", "i32")],
         "r_fneg": [("frozen", "f64"), ("measured", "f64")],
         "r_c3": [("frozen", "i32"), ("measured", "i32")],
         # owner 2026-11-11 Q4 (cq-padp): a final value read only by an uncomputed flag is not cleaned per trip
         "r_padp": [("measured", "i32")],
         "r_opnd": [("frozen", "i32"), ("measured", "i32"), ("rule6_image", "i32")],
         # Q4 (review R2 q6): read only as a phase's angle (a phase rotates no rail of it): not cleaned per trip
         "r_phang": [("measured", "i32")]}
# cq-fx3s / cq-aqbw: the reverse loop deferred until after the readers of the loop's exit values (no copy-out).
DEFERRED_PROBE = PROBES / "deferred.O1.ll"
DEFERRED = {"f_arm": [("frozen", "i32"), ("measured", "i32")],
            "f_arm_brk": [("frozen", "i32"), ("measured", "i32")],
            "f_arm_phase": [("frozen", "i32"), ("measured", "i32")],
            "f_oracle": [("measured", "i32")],
            "f_partial": [("frozen", "i32"), ("measured", "i32")]}
# cq-8lf8: y = 3x + 1 measured when n == 7 only; at n = 2, 3 the loop path keeps no garbage rail.
MEASURED_PROBE = PROBES / "measured_some.O1.ll"
# cq-ot39: a quantum loop invariant LICM hoisted into the guarded preheader (resolved on the loop's exit path).
HOISTED_PROBE = PROBES / "hoisted.O1.ll"
HOISTED = ["fk3", "fk1", "c4"]
# cq-r8-d (185): a guarded deferred reverse placed at the return after later loops (its guard and seed carried
# over joins whose phis are still being filled; SSAUpdater made them poison).
CARRY_PROBE = PROBES / "guard_carry.O1.ll"
CARRY = ["g_carry"]
# cq-nqa6: a multi-exit case-3 loop (bound at the header, quantum exit at the latch) whose counter is read after it.
MXREAD_PROBE = PROBES / "mx_read.O1.ll"
MXREAD = ["p_find", "p_find2"]
# cq-igqp: a carried register rotated in place in the trip (classical bound; quantum bound and exit, the cutoff): the
# rail the header phi names on trip 0 is never uncomputed through and freed dirty.
CARRIED_PROBE = PROBES / "carried_rot.O1.ll"
CARRIED = ["p38", "p38_cut", "p38_cutx"]
MEASURED = {"m_r8": [("measured", "i32"), ("kept_entangled", "i32"), ("measured", "i32")],
            "m_r8b": [("measured", "i32"), ("measured", "i32")],
            "m_r8c": [("measured", "i32"), ("kept_entangled", "i32"), ("measured", "i32")],
            # cq-ien86: no loop (also in MEASURED_SEC6: no reverse loop to look for); x * 3 is cleaned before the 2nd ry.
            "m_r8d": [("measured", "i32"), ("measured", "i32")]}
# cq-zpe8: measured on one arm and again after the join's loop; §6 only (the kept rails depend on the arm; the
# loop is classical, so no reverse loop).
MEASURED_SEC6 = ["m_join", "m_join2", "m_r8d"]
# cq-50qq: m_join2 at c == d == 0 (measured nowhere): x is kept (frozen), y is cleaned under the classical flag. The observable
# volatile store m_sink = c is a bus store, kept with its tape slot and value rail (rules 5 sentence 3, 24).
MEASURED_NONE = {"m_join2": [("frozen", "i32"), ("store_kept", "i32"), ("tape_slot", "i32")]}
# 176: a trip-local sub-loop (value(x) read by the oracle flag only) reversed inside its parent's trip.
TRIPLOCAL_PROBE = PROBES / "triplocal.O1.ll"
TRIPLOCAL = ["t_grover"]
# 72, 188: QRAM stores in a classically bounded trip (F1b: the reverse loop deferred after the array's later uses).
QRAM_PROBE = PROBES / "qram_trip.O1.ll"
QRAM = ["q_fill", "q_hist"]
# cq-djnk, cq-9o04: kept rails after a loop that writes memory (every sample). Rule 5 sentence 3: every bus store that is not
# the in-place form is kept with its tape slot and value rail. k_hist: the measured values and the 16 byte stores of
# `h[4] = {0}` (rule 22: a kept tape slot each, one kept seed rail; the loop's own increments are reversed). k_whole: x,
# the measured cells, and the four stores of the loop (tape slot and value rail each).
MEMKEEP_PROBE = PROBES / "memkeep.O1.ll"
MEMKEEP = {"k_hist": [("measured", "i32"), ("measured", "i32"), ("store_kept", "i8")] + [("tape_slot", "i8")] * 16,
           "k_whole": [("frozen", "i32")] + [("measured", "i32")] * 4 + [("store_kept", "i32")] * 4 +
                      [("tape_slot", "i32")] * 4}
# cq-w3cd: a classical branch or switch nested in a quantum arm of a trip (rule 8), its mixed join (rule 9).
CARM_PROBE = PROBES / "carm.O1.ll"
CARM = ["a_diamond", "a_inner", "a_phase"]
# cq-w3cd: loops nested in a case-3 trip (rule 14: the inner chain seeded by the outer trip rail).
C3NEST_PROBE = PROBES / "c3nest.O1.ll"
C3NEST = ["n_inner1", "n_inner3", "n_phase"]
# cq-w3cd: a case-3 exit test with several quantum disjuncts (one flag, rule 8).
C3TWO_PROBE = PROBES / "c3two.O1.ll"
C3TWO = ["t_or", "t_bool", "t_do"]
# cq-mgkr: clone calls with a quantum result and libm intrinsics in a classically bounded trip (rule 18 in rule 14).
CALLS_PROBE = PROBES / "calls.O1.ll"
CALLS = ["lc_call", "lc_libm", "lc_chain"]
# cq-l56v: a quantum-exit loop nested in a classically bounded trip (rule 14 nested K-loops; musl __rem_pio2_large).
KNEST_PROBE = PROBES / "knest.O1.ll"
KNEST = ["k_in_c", "k_in_arm", "k_in_c3"]
# cq-l56v: a case-3 multi-exit loop whose exit arm branches (rule 8 flags, rule 9 selects), nested in a classical trip.
# cq-bqbty: a rule-6 update past a classical join of the trip.
R6JOIN_PROBE = PROBES / "r6_join.O1.ll"
R6JOIN = ["r6_join"]
# cq-ff5xx: a carried byte whose start is a skipped zext of a bool register (rule 3 view) read wide by the loop module.
ZEXT_START_PROBE = PROBES / "zext_start.O1.ll"
ZEXT_START = ["zs_carried"]
# cq-d4c4m: a rule-6 update whose block is not its segment's last (a memset loop after it).
R6MID_PROBE = PROBES / "r6_mid.O1.ll"
R6MID = ["r6_mid_join", "r6_mid_head"]
# cq-kk46l: a classical branch in a K-loop nested in a classically bounded trip stays a real br in the K-loop's rolled
# trip (rule 8: no seed of the classical condition).
KNEST_CBR_PROBE = PROBES / "knest_cbr.O1.ll"
KNEST_CBR = ["kc_reg", "kc_sel"]
KNEST_CBR_BR = {"kc_reg": 4, "kc_sel": 4}   # entry -> at least this many conditional br, and no cqrt_alloc_i1 of a value
C3ARM_PROBE = PROBES / "c3arm.O1.ll"
C3ARM = ["arm_branch"]
MXNEST_PROBE = PROBES / "mxnest.O1.ll"
MXNEST = ["mx_nest"]
# cq-l56v: a classical value read after a case-3 loop (capture rail); a seed rotated by every trip (was a fatal probe).
C3IDX_PROBE = PROBES / "c3idx.O1.ll"
C3IDX = ["c3_index", "c3_mixed"]
SEED_PROBE = PROBES / "fatal_carried_seed.O1.ll"
SEED = ["p38_seed"]
# cq-j5mq: several classical exit edges into one exit block, also from a sub-loop.
EXIT_EDGES_PROBE = PROBES / "exit_edges.O1.ll"
EXIT_EDGES = ["two_exits", "arm_exits", "nested_exits"]
# cq-wyu4: a carried register read by a record the reverse loop undoes, rotated by a direct cq_theta later in the trip
# or in the next trip (the record kept on the runs where the gate acted after it, undone where none did).
ROT_READ_PROBE = PROBES / "rot_after_read.O1.ll"
ROT_READ = ["r_after", "r_before"]
# CR rule 14 with rules 8, 9: a classical exit into the exit arm (case 3, strlen's and strcpy's shape; case 1, cq-y7kw), the
# arm's loops, a sub-loop that also leaves its parent (printf_core's), a loop right after a loop, a guard's value at C.
EXIT_ARM_PROBE = PROBES / "exit_arm.O1.ll"
EXIT_ARM = ["pc5b", "pa2b", "pa1b", "pc4", "pa5", "pc3"]
# cq-2xl5 (nr-Y40): each exit_arm entry only calls the noinline function holding the loop, lowered in place under its own
# name; the reverse loop (push/pop) is there. A loop with no classical bound (scan's, wordscan's) is a K-loop (rule 14
# case 2), not a classically bounded loop: its function also keeps rule 14's a_K (the checker's structural reading,
# run.kept_ak_module); the rolled K-loop has a reverse loop too (cq-9kcq).
LOOP_IN = {"pc5b": ("cf", False), "pa2b": ("g", False), "pa1b": ("h", False), "pa5": ("chrn", False),
           "pc4": ("scan", True), "pc3": ("wordscan", True)}   # (function, a K-loop)
# cq-os2bx (owner Q1): musl __fwritex's shape, an exit arm with a call and stores runs once after the loop.
ARM_ONCE_PROBE = PROBES / "arm_once.O1.ll"
ARM_ONCE = ["ao_write"]
# The loop is fwritex's (noinline, lowered in place): its reverse loop is in fwritex, never in the entry's body.
LOOP_FN = {"ao_write": "fwritex"}
# cq-qb3n (CR rules 2, 5): a do-while measuring a classical join of the carried value and an arm's update every trip.
RUS_PROBE = PROBES / "rus.O1.ll"
RUS = ["rus_xor", "rus_mul"]
# cq-2xl5 (CR rules 2, 5, 14): a loop's exit value measured on some classical paths only (a sub-loop leaving its parent).
SUB_LEAVE_PROBE = PROBES / "sub_leave.O1.ll"
SUB_LEAVE = ["sl_goto", "sl_nest"]
# cq-jos4q (CR rules 2, 14): the previous trip's value measured after the loop, another exit value read in place.
PREV_MEASURED_PROBE = PROBES / "prev_measured.O1.ll"
PREV_MEASURED = ["pm_old", "pm_both", "pm_cur"]   # pm_cur: cq-gty1h, the in-place exit value measured
# cq-2xl5 (CR rules 2, 5, 14 case 3): several classical exit tests, the measured exit value a select over the copies out.
C3_EXITS_PROBE = PROBES / "c3_exits.O1.ll"
C3_EXITS = ["me_eq", "me_lt"]
# cq-krhay (CR rules 3, 6, 14, 21): a walked pointer with a quantum exit read after the loop.
PTR_EXIT_PROBE = PROBES / "ptr_exit.O1.ll"
PTR_EXIT = ["pe_start", "pe_phi", "pe_fwd", "pe_mix"]
# cq-0u5ti (CR rules 8, 14): a classical branch in a quantum arm of a trip whose predicate has a non-literal classical part.
ABORT_COVER_PROBE = PROBES / "abort_cover.O1.ll"
ABORT_COVER = ["ac_ret"]
# cq-uepm8 (CR rules 14 case 3, 16): a mid-trip classical exit into a noreturn arm after a quantum exit at the header.
MID_ABORT_PROBE = PROBES / "mid_abort.O1.ll"
MID_ABORT = ["ma_sum"]
# cq-6ce8r (CR rules 9, 14 case 3): the latch test behind a switch case that falls through into an exiting case.
FALL_EXIT_PROBE = PROBES / "fall_exit.O1.ll"
FALL_EXIT = ["fe_fall"]
# cq-cd38g (CR rules 6, 14 case 1): three classical exits of a loop carrying a rail, only one returns it.
EXIT_DEAD_PROBE = PROBES / "exit_dead.O1.ll"
EXIT_DEAD = ["f"]
# cq-0u5ti (CR rules 8, 9, 14 case 3): a case-3 sub-loop's exit arm also entered from the outer header by a quantum edge only.
C3_TAIL_PROBE = PROBES / "c3_tail.O1.ll"
C3_TAIL = ["ct_skip"]
# cq-vvjel (CR rule 14 case 1): a classical switch with gotos between cases and -O1's unreachable default in the trip.
SWITCH_DEAD_PROBE = PROBES / "switch_dead.O1.ll"
SWITCH_DEAD = ["sd_goto"]
# cq-zmsl2 (CR rule 6 in a classically bounded loop, rules 14, 17; owner 2026-11-29): each update of a carried register in
# a trip is the in-place gate on the carried rail (these core gates in the body, no add/sub template of the register).
# cq-54tjb (176 with a constant trip count): the trip-local value(x) loop entered by falling through is reversed in the
# trip; deferred to the parent's reverse loop its load copies were un-copied after the cells' Ry (overtaken, kept).
CLEANUP_PROBE = PROBES / "loop_cleanup.O1.ll"
CLEANUP = {"lc_oracle": [("store_kept", "i16"), ("tape_slot", "i16")]}
# cq-oub66 (CR rule 5 scheduling invariant, Memory sentence 1; rule 14): an inline predicate's temporaries and load copies,
# straight-line and in its classical loop (whose deferred reverse too), are undone before the next loop rotates a cell they
# read (a memory version change): none is left overtaken. pc_arm keeps only the outer branch's two condition copies.
PRED_CLEANUP_PROBE = PROBES / "pred_cleanup.O1.ll"
_PC_MEM = [("frozen", "i32")] + [("store_kept", "i8"), ("tape_slot", "i8")] * 9
PRED_CLEANUP = {"pc_line": _PC_MEM, "pc_arm": _PC_MEM + [("overtaken", "i1")] * 2}
R6INPLACE_PROBE = PROBES / "r6_inplace.O1.ll"
R6INPLACE = {"ip_one": [r"@cqrt_add_i8\("], "ip_chain": [r"@cqrt_sub_i8\(", r"@cqrt_add_i8\("],
             "ip_inv": [r"@cqrt_sub_i8\(", r"@cqrt_add_i8\(", r"@cqrt_invert_begin\("],
             # cq-810fs: rem -= W[i]; …; rem += q ? 0 : W[i], folded by clang into a select of the update: two gates
             "ip_bare": [r"@cqrt_addc_i8\(", r"@cqrt_add_i8\("],
             # cq-ou3wl: ip_bare's loop in a region with u read after the select: the same two gates, u's reader a copy
             # (copy_i8 before the second gate, cleaned by rule 6 from the image: t = sub(rem, d), copy(t, c))
             "sou_after": [r"@cqrt_addc_i8\(", r"@cqrt_add_i8\(", r"@cqrt_invert_begin\(", r"@cqrt_copy_i8\("]}
# cq-1arj3 (CR rules 3, 6, 14): a register carried at a wider type (zext on entry, trunc or mask around its updates) is
# updated in place at its own width: the core gate at i16, no add/sub/zext/trunc template of it.
NARROW_PROBE = PROBES / "narrow_carried.O1.ll"
NARROW = {"nc_sub": [r"@cqrt_sub_i16\("], "nc_mask": [r"@cqrt_add_i16\("]}
ENTRIES = ["p_acc", "p_brk", "p_nest", "p_mod", "p_nb", "p_horner", "p_arm", "p_phase", "p_cjoin", "p_tphase", "p_bwb", "p_g2"]
ENTRY_LIMIT = 180   # cq-1dx6: an entry with no verdict by then is a reported failure, not a silent hang
JOBS = min(int(os.environ.get("CQCHECK_JOBS", "2")), 4)
SURFACE = re.compile(r"call [^@]*@(cq_theta_\w+|cq_measure_\w+|cq_phi|__cq_invert_\w+)\(")


def body(module: str, fn: str) -> str:
    m = re.search(r"^define [^\n]*@" + re.escape(fn) + r"\(.*?^}", module, re.S | re.M)
    return m.group(0) if m else ""


def check_probe(a, probe: Path, entries, out: Path) -> int:
    lowered = out / (probe.stem + ".lowered.ll")
    r = subprocess.run([a.opt, f"-load-pass-plugin={a.plugin}", "-passes=cq-lower", "-S", str(probe), "-o",
                        str(lowered)], capture_output=True, text=True)
    if r.returncode != 0:
        print("FAIL cq-lower " + probe.name + ": " + (r.stderr.strip().splitlines() or ["?"])[0], flush=True)
        return 1
    v = subprocess.run([a.opt, f"-load-pass-plugin={a.plugin}", "-passes=cq-verify", "-disable-output",
                        str(lowered)], capture_output=True, text=True)
    if v.returncode != 0:
        print("FAIL cq-verify " + probe.name + ": " + (v.stderr.strip().splitlines() or ["?"])[0], flush=True)
        return 1
    text = lowered.read_text()
    def one(e: str) -> int:
        b = body(text, e)
        why = []
        if not b:
            why.append("no lowered body")
        if SURFACE.search(b):
            why.append("a CQ.h surface call is left")
        if e in KNEST_CBR_BR:
            nbr = len(re.findall(r"^  br i1 ", b, re.M))
            if nbr < KNEST_CBR_BR[e] or re.search(r"@cqrt_alloc_i1\(i1 %", b):
                why.append(f"{nbr} conditional br or a seed of a classical i1: the classical branch is seeded (rule 8)")
        if probe == NARROW_PROBE:
            why += [f"no {g}" for g in NARROW[e] if not re.search(g, b)]
            if re.search(r"@cq_template_(add|sub|zext|trunc)_i(16|32)", b):
                why.append("a template of the register: not updated in place at its own width")
        if probe == R6INPLACE_PROBE:
            why += [f"no {g}" for g in R6INPLACE[e] if not re.search(g, b)]
            if len(re.findall(r"@cq_template_(?:add|sub)_i8\(", b)) > (e == "sou_after"):   # sou_after: its copy's clean-up
                why.append("an add/sub template of the register: the update is not the in-place gate (rule 6)")
        if probe == EXIT_ARM_PROBE and e in LOOP_IN:
            fn, kloop = LOOP_IN[e]
            lb = body(text, fn)
            if not lb or "@cqrt_push(" not in lb or "@cqrt_pop()" not in lb:
                why.append(f"{fn}: no push/pop: the reverse loop is missing")
            if kloop:
                sys.path.insert(0, str(ROOT / "checker"))
                from cqcheck import run as cqrun
                if "@cqe__set_kept_ak(" not in body(cqrun.kept_ak_module(text), fn):
                    why.append(f"{fn}: no kept a_K: the loop with no classical bound is no K-loop (rule 14 case 2)")
        elif e not in MEASURED_SEC6 and ("@cqrt_push(" not in (lb := body(text, LOOP_FN.get(e, e))) or
                                         "@cqrt_pop()" not in lb):
            why.append(LOOP_FN.get(e, e) + ": no push/pop: the reverse loop is missing")
        t0 = time.time()
        try:
            c = subprocess.run([sys.executable, "-m", "cqcheck", "user", "--o1", str(probe), "--lowered", str(lowered),
                                "--entry", e, *cqtest.light()], capture_output=True, text=True, cwd=ROOT / "checker",
                               timeout=ENTRY_LIMIT)
            if c.returncode != 0 or "PASS" not in c.stdout + c.stderr:
                why.append("§6 against the C program: " + ((c.stdout + c.stderr).strip().splitlines() or ["?"])[-1])
        except subprocess.TimeoutExpired:
            why.append(f"§6 against the C program: no verdict in {ENTRY_LIMIT} s")
        # cq-1dx6: every entry reports as it ends, with its time.
        print(("FAIL " if why else "ok   ") + f"{probe.stem} {e} {time.time() - t0:.0f}s" +
              ("" if not why else ": " + "; ".join(why)), flush=True)
        return bool(why)
    with concurrent.futures.ThreadPoolExecutor(max_workers=JOBS) as pool:
        return sum(pool.map(one, entries))


def check_kept(probe: Path, lowered: Path, entry: str, want, pick=None) -> str:
    """'' when every sample with trip count 2 or 3 (or every sample `pick` accepts) keeps exactly `want`
    (role, width), else why not."""
    import collections
    import tempfile
    sys.path.insert(0, str(ROOT / "checker"))
    from cqcheck import run, sampling, user
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        lowp = work / f"user_{entry}.lowered.ll"
        lowp.write_text(lowered.read_text())
        spec, exdir = user.build_spec(probe.read_text(), entry, work)
        c_module = next(exdir.glob("*.O1.ll"))
        ss = sampling.sample_set(spec, exdir, exempt_baseline=False)
        pick = pick or (lambda args: int(args[-1], 16) in (2, 3))
        chosen = [x for x in ss.samples if pick(x["args"])][:24]
        if not chosen:
            return "no sample selected"
        hist = collections.Counter()
        for r in run.run_samples(lowp, spec, chosen, "ours", 4, c_module=c_module):
            # a kept row with "n" stands for n rails (cqcheck.kept)
            hist[tuple(sorted((k.get("role"), k.get("w")) for k in (r.kept or []) for _ in range(k.get("n", 1))))] += 1
        if set(hist) != {tuple(sorted(want))}:
            return "kept rails " + str(dict(hist)) + ", want " + str(sorted(want))
    return ""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--plugin", required="--list" not in sys.argv)
    ap.add_argument("--opt", required="--list" not in sys.argv)
    cqtest.add_args(ap)
    ap.add_argument("--entry", action="append", help="check only these entries of loops.O1.ll")
    ap.add_argument("--group", action="append", choices=["loops", "slots", "rule6", "deferred", "measured", "hoisted", "carry", "fatal", "triplocal", "qram", "mxread", "memkeep", "carried", "carm", "c3nest", "c3two", "calls", "knest", "knest_cbr", "r6join", "r6mid", "c3arm", "mxnest", "c3idx", "seed", "exit_edges", "exit_arm", "rot_read", "arm_once", "rus", "sub_leave", "prev_measured", "c3_exits", "ptr_exit", "abort_cover", "mid_abort", "fall_exit", "c3_tail", "switch_dead", "r6inplace", "zext_start", "cleanup", "exit_dead", "narrow"],
                    help="run only these probe groups (default: all)")
    a = ap.parse_args()
    out = ROOT / "build" / "tests" / "loops-classical" / "out"
    out.mkdir(parents=True, exist_ok=True)
    failures = 0
    want = set(a.group or (["loops"] if a.entry and not a.list else ["loops", "slots", "rule6", "deferred", "measured", "hoisted", "carry", "fatal", "triplocal", "qram", "mxread", "memkeep", "carried", "carm", "c3nest", "c3two", "calls", "knest", "knest_cbr", "r6join", "r6mid", "c3arm", "mxnest", "c3idx", "seed", "exit_edges", "exit_arm", "rot_read", "arm_once", "rus", "sub_leave", "prev_measured", "c3_exits", "ptr_exit", "abort_cover", "mid_abort", "fall_exit", "c3_tail", "switch_dead", "r6inplace", "zext_start", "cleanup", "exit_dead", "narrow"]))
    groups = []
    if "loops" in want:
        groups.append((PROBE, a.entry or ENTRIES))
    if "slots" in want:
        groups.append((SLOT_PROBE, SLOT_ENTRIES))
    if "rule6" in want:
        groups.append((RULE6_PROBE, list(RULE6)))
    if "deferred" in want:
        groups.append((DEFERRED_PROBE, list(DEFERRED)))
    if "measured" in want:
        groups.append((MEASURED_PROBE, list(dict.fromkeys(list(MEASURED) + MEASURED_SEC6))))
    if "hoisted" in want:
        groups.append((HOISTED_PROBE, HOISTED))
    if "mxread" in want:
        groups.append((MXREAD_PROBE, MXREAD))
    if "triplocal" in want:
        groups.append((TRIPLOCAL_PROBE, TRIPLOCAL))
    if "qram" in want:
        groups.append((QRAM_PROBE, QRAM))
    if "carry" in want:
        groups.append((CARRY_PROBE, CARRY))
    if "memkeep" in want:
        groups.append((MEMKEEP_PROBE, list(MEMKEEP)))
    if "carried" in want:
        groups.append((CARRIED_PROBE, CARRIED))
    for g, probe, entries in (("carm", CARM_PROBE, CARM), ("c3nest", C3NEST_PROBE, C3NEST), ("c3two", C3TWO_PROBE, C3TWO),
                                 ("calls", CALLS_PROBE, CALLS), ("knest", KNEST_PROBE, KNEST),
                                 ("knest_cbr", KNEST_CBR_PROBE, KNEST_CBR),
                                 ("r6join", R6JOIN_PROBE, R6JOIN),
                                 ("zext_start", ZEXT_START_PROBE, ZEXT_START),
                                 ("r6mid", R6MID_PROBE, R6MID),
                                 ("c3arm", C3ARM_PROBE, C3ARM), ("mxnest", MXNEST_PROBE, MXNEST),
                                 ("c3idx", C3IDX_PROBE, C3IDX), ("seed", SEED_PROBE, SEED),
                                 ("exit_edges", EXIT_EDGES_PROBE, EXIT_EDGES), ("exit_arm", EXIT_ARM_PROBE, EXIT_ARM),
                                 ("rot_read", ROT_READ_PROBE, ROT_READ), ("arm_once", ARM_ONCE_PROBE, ARM_ONCE),
                                 ("rus", RUS_PROBE, RUS), ("sub_leave", SUB_LEAVE_PROBE, SUB_LEAVE),
                                 ("prev_measured", PREV_MEASURED_PROBE, PREV_MEASURED),
                                 ("c3_exits", C3_EXITS_PROBE, C3_EXITS),
                                 ("ptr_exit", PTR_EXIT_PROBE, PTR_EXIT),
                                 ("abort_cover", ABORT_COVER_PROBE, ABORT_COVER),
                                 ("mid_abort", MID_ABORT_PROBE, MID_ABORT),
                                 ("fall_exit", FALL_EXIT_PROBE, FALL_EXIT),
                                 ("exit_dead", EXIT_DEAD_PROBE, EXIT_DEAD),
                                 ("c3_tail", C3_TAIL_PROBE, C3_TAIL),
                                 ("switch_dead", SWITCH_DEAD_PROBE, SWITCH_DEAD),
                                 ("r6inplace", R6INPLACE_PROBE, list(R6INPLACE)),
                                 ("narrow", NARROW_PROBE, list(NARROW)),
                                 ("cleanup", CLEANUP_PROBE, list(CLEANUP)),
                                 ("cleanup", PRED_CLEANUP_PROBE, list(PRED_CLEANUP))):
        if g in want:
            groups.append((probe, entries))
    units = []
    for probe, entries in groups + ([(p, re.findall(r"^define (?!internal|private)[^\n]*@(\w+)\(", p.read_text(), re.M))
                                     for p, _ in FATAL] if "fatal" in want else []):
        for e in entries:
            k = probe.name.replace(".O1.ll", "") + ":" + e
            units.append((k, lambda probe=probe, e=e, k=k: check_probe(a, probe, [e], cqtest.unit_out(a, out, k))))

    def kept_unit(probe, e, kept, pick, label, k):
        d = cqtest.unit_out(a, out, k)
        lowered = d / (probe.stem + ".lowered.ll")
        r = subprocess.run([a.opt, f"-load-pass-plugin={a.plugin}", "-passes=cq-lower", "-S", str(probe), "-o",
                            str(lowered)], capture_output=True, text=True)
        if r.returncode != 0:
            print("FAIL cq-lower " + probe.name + ": " + (r.stderr.strip().splitlines() or ["?"])[0], flush=True)
            return 1
        why = check_kept(probe, lowered, e, kept, pick)
        print(("FAIL " if why else "ok   ") + e + label + ("" if not why else ": " + why), flush=True)
        return bool(why)

    tables = [(group, probe, table, None, " kept") for group, probe, table in
              (("rule6", RULE6_PROBE, RULE6), ("deferred", DEFERRED_PROBE, DEFERRED), ("measured", MEASURED_PROBE, MEASURED))]
    tables += [("memkeep", MEMKEEP_PROBE, MEMKEEP, lambda args: True, " kept")]
    tables += [("cleanup", probe, table, lambda args: True, " kept")
               for probe, table in ((CLEANUP_PROBE, CLEANUP), (PRED_CLEANUP_PROBE, PRED_CLEANUP))]
    tables += [("measured", MEASURED_PROBE, MEASURED_NONE, lambda args: all(int(v, 16) == 0 for v in args),
                " kept (measured nowhere)")]
    for group, probe, table, pick, label in tables:
        if group not in want:
            continue
        for e, kept in table.items():
            k = probe.name.replace(".O1.ll", "") + ":" + e + (":kept-none" if "nowhere" in label else ":kept")
            units.append((k, lambda probe=probe, e=e, kept=kept, pick=pick, label=label, k=k:
                          kept_unit(probe, e, kept, pick, label, k)))
    failures += cqtest.run(a, units)
    if a.list:
        return 0
    print("FAILED" if failures else "ok")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
