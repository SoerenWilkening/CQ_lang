#!/usr/bin/env python3
"""tests/bus-alloc: the shapes of rules 16 Allocation, 20 Allocation, 22 and §0 K2 no corpus example witnesses.

probes/alloc.O1.ll (clang -O1 -include CQ.h of alloc.c): cq-lower and cq-verify accept it, the entry's structural facts
hold, and the entry is §6-equal to its own C program (`python3 -m cqcheck user`, the C oracle).
probes/k2.O1.ll: K2's resolution, structural only: a rail size or length with no bound has inputs past any K2 the
sampler cannot compare against C.
probes/alloc_nobuiltin.O1.ll (clang -O1 -fno-builtin -include CQ.h of alloc_nobuiltin.c, cq-15amv): malloc, calloc, realloc
and free with no allockind, the allocation by its rule-16 name alone, at rail sizes, the result compared with NULL; each
entry has a __cq_alloc and is §6-equal to its C program (the full `cqcheck user`).
probes/calloc_exact.O1.ll (clang -O1 -fno-builtin -include CQ.h of calloc_exact.c; owner 2026-11-12, cq-mrdkr): calloc's size is
the exact product: a rail operand keeps or_i1(umul overflow, n*s > K2); classical operands that overflow give NULL and no
__cq_alloc call; each entry §6-equal to its C program (the full `cqcheck user`).
probes/inplace.O1.ll, probes/inplace_loop.O1.ll: rule 5's in-place form, the shapes that stay the form and the shapes that
are a kept store instead; each entry §6-equal to its C program (`--light`).
probes/hostload.O1.ll (cq-cqt5b): rule 20 Host-resident, a constant-table load at a classical address under a quantum
predicate is the host load (no bus access, no angle rail), reading 0 outside the object; each entry §6-equal (`--light`).
probes/inplace_pred.O1.ll (cq-eo3vg, cq-iyl1a): rule 5's in-place form under a quantum predicate: at a classical address
the controlled gate on the cell handle (a load copy of the same cell, the flag, un-copied after it and not freed), at an
address rail _controlled swaps; each entry §6-equal (`--light`).
probes/loadrelax.O1.ll (cq-eo3vg, cq-iyl1a): rule 9, a bus load at a classical address under a quantum predicate that only
the merge select under that predicate reads is the cell handle (no bus access); a load copy a store in the arm keeps stays
_controlled; each entry §6-equal (`--light`).
probes/cell.O1.ll (cq-iyl1a): rules 5, 9, 20 at a classical address: the in-place form's gates on the cell handle (plain,
under a predicate, in cq_invert, in a callee and its _ctl clone), a load read through the cell handle (in a callee and its
twin too), a measured load measured on the cell handle; a load copy that stays (read after an in-place gate on its cell,
the value of a store) and a composite update under a predicate that keeps its swaps; __cq_data at a classical address
(cq-q4ykp: a computed value stored or swapped back, not a pointer, not in the cell form); each entry §6-equal (`--light`).
probes/cell_reader.O1.ll (cq-xdp8z): rule 5's in-place form with changes whose stored zext is read outside the chain, and
a load copy the next form un-copies only when nothing computed from it is read after the store; §6-equal (`--light`).
probes/tables.O1.ll (cq-xdp8z, cq-810fs): rule 20 constant tables (SPEC_ISSUES): a load at a quantum index is the unary-
iteration lookup (and_i1 decode, CNOTs), two tables at one index share it, nothing of it is pushed in a classically
bounded loop, in a cq_invert region too, its index bounded by !range, selects and the table's extent at no invented
width (cq-jms5y, cq-88mxy); a select of two tables at a classical index is the select of host loads; each
entry §6-equal (`--light`).
probes/hostglobal.O1.ll (cq-q4yi5): rule 20 (c), an internal non-constant global filled by plain stores is host-resident
(a classical angle, no bus access); a rail stored into one, a store under a quantum predicate, or a store in a _ctl clone
puts it on the bus; a callee's plain load of such a global places its twin as a bus load does (hg_twin); each entry
§6-equal (`--light`).
probes/argvhost.O1.ll, argvdemote.O1.ll (cq-tx88t): rule 20 (d), main's argv memory is host-resident: argv[1] is no bus load
(no 8-byte qram load, no __cq_pointer), atoi/strtol of it plain host calls, a static helper's loop over it plain loads, a
load under a quantum predicate tested by __cq_argv_in; a rail stored into argv[1][0] puts argv memory on the bus.
Structural only: `cqcheck user` drives no main(argc, argv).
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
OUT = ROOT / "build" / "tests" / "bus-alloc" / "out"

ALLOC = r"call ptr @__cq_alloc\(i64 %s, i64 %s\)"
OVERFLOW = r"@cq_template_icmp_ugt_i64_hl\("
# entry -> (patterns that must occur, patterns that must not)
ENTRIES = {
    "p_calloc": ([ALLOC % ("16", "16")], [OVERFLOW]),
    "p_calloc_rail": ([ALLOC % ("4096", "16")], [OVERFLOW]),   # (x & 3) + 1 is at most 4 elements: B <= K2
    "p_aligned": ([ALLOC % ("64", "64")], []),
    "p_vla_rail": ([ALLOC % ("4096", "16")], [OVERFLOW, "stacksave", "stackrestore"]),
    "p_copy_runtime": (["@cqrt_qram_load_i8_hl\\(", "@cqrt_qram_store_i8_hl\\("], []),
    "p_copy_pred": (["@cqrt_qram_load_i8_hl_controlled\\(", "@cqrt_qram_store_i8_hl_controlled\\("], []),
    "p_copy_len_pred": (["@cqrt_and_i1\\(", "@cq_template_icmp_ugt_i64_hl_unc\\("], []),
    "p_set_rail": (["@cqrt_qram_store_i8_hl_controlled\\("], []),
    "p_set_pred": (["@cqrt_qram_store_i8_controlled\\(", "@cq_template_add_i64_hl_unc\\("], ["@cqrt_alloc_i8\\(i8 7\\).*\n.*\n.*@cqrt_alloc_i8\\(i8 7\\)"]),
    "p_copy_rails": (["@cqrt_qram_load_i8\\(", "@cqrt_qram_store_i8\\("], []),
    "p_move": (["@cqrt_push\\(", "@cqrt_pop\\("], []),
    # The length's load copy: un-copied and freed before the copy's first store (rule 5 sentence 1).
    "p_len_loaded": ([r"(?s)@cqrt_qram_load_i8_unc\(i32 (%\d+),[^\n]*\n\s*call void @cqrt_free\(i32 \1\)(?:(?!@cqrt_qram_load_i8_unc).)*"
                      r"@cqrt_pop\(\)"], []),
    "p_realloc_pred": ([ALLOC % ("16", "16"), "@cqrt_qram_load_i64_hl_controlled\\("], []),
    "p_free_pred": ([], ["@free\\("]),
    "p_vla_loop": ([], ["stacksave", "stackrestore"]),
}
# cq-15amv: the allocation by name (no allockind); entry -> its __cq_alloc calls (size, align).
NOBUILTIN = {
    "n_calloc_count": [("4096", "16")],
    "n_calloc_size": [("4096", "16")],
    "n_calloc_both": [("4096", "16")],
    "n_calloc_wide": [("4096", "16")],
    "n_malloc": [("4096", "16")],
    "n_malloc_fold": [("4096", "16")],   # cq-yt5lz: the result classical over a == NULL, no measurement
    "n_realloc": [("4", "16"), ("4096", "16")],
}
# cq-mrdkr: entry -> patterns its lowered body must hold.
KEPT_OR = r"@cq_template_umul_overflow_i64(?:_hl)?\(.*\n.*@cq_template_icmp_ugt_i64_hl\(.*\n.*@cqrt_alloc_i1\(i1 false\)\n\s*call void @cqrt_or_i1\("
CALLOC = {
    "c_rails": [KEPT_OR, ALLOC % ("4096", "16")],
    "c_rail_count": [KEPT_OR, ALLOC % ("4096", "16")],
    "c_classical": [r"@llvm\.umul\.with\.overflow\.i64\(", r"phi ptr \[ null, "],
}
# Rule 5 In-place form: entry -> does its body hold the form at i32: the swaps at an address rail, at a classical address a
# gate whose target is a cell handle (cq-iyl1a)?
SWAP = r"@cqrt_qram_swap_i32"


def cell_targets(b, w):
    """The gates of body b whose target is a cqrt_cell_<w> result (BACKEND_ABI §1.10 Cell handle)."""
    cells = set(re.findall(r"(%[\w.]+) = call i32 @cqrt_cell_" + w + r"\(", b))
    out = []
    for m in re.finditer(r"call void @cqrt_(\w+?)_" + w + r"(?:_qangle)?(_controlled)?\(([^)]*)\)", b):
        op, ctl, args = m.group(1), m.group(2), [x.split()[-1] for x in m.group(3).split(",")]
        args = args[1:] if ctl else args
        t = args[1] if op in ("add", "sub", "copy") else args[0] if op in ("ry", "xorc", "addc") else None
        if t in cells:
            out.append(m.group(0))
    return out


def has_form(b, w="i32"):
    return bool(re.search(SWAP.replace("i32", w), b)) or bool(cell_targets(b, w))
INPLACE = {
    "inplace": {
        "ip_read_add": True,             # cq-q148y: a plain load's copy for the reader, the form at the store
        "ip_read_theta": False,          # cq-q148y: the reader needs the swap-in before a bus load: a kept store
        "ip_read_theta_nobus": True,
        "ip_before_prev": False,         # cq-i2gdy: a step before the preceding store is not in the interval
        "ip_before_prev_change": False,
        "ip_change_reader": True,        # rule 5 Readers: both changes' addresses are gep chains over live values, d = the AND of two tests
        "ip_change_reader_d": True,
        "ip_prev_form_reader": True,
        "ip_loop_k": False,              # cq-5cie9: the store runs again without its load
        "ip_loop_classical": False,
        "ip_loop_classical_i": False,
        "ip_narrow_prev": False,         # cq-6cup9: the preceding store does not cover the wide cell
        "ip_wide_prev": True,
        "ip_wide_prev_change": False,    # a change of the interval may have written the high cells
        "ip_wide_prev_change_q": False,
    },
    "inplace_loop": {"ip_loop_theta_out": False, "ip_loop_theta_other": False, "ip_loop_theta_measure": False,
                     "ip_loop_theta_after": False},
    "keptstore": {"ks_phi": False},       # cq-xoc4: a merge stored behind a classical branch is kept only where stored
}
# Rule 20 Host-resident (cq-cqt5b): entry -> (patterns that must occur, patterns that must not) in its lowered body.
HOSTLOAD = {
    "hl_table": ([r"load i8, ptr %cq\.hostptr", r"@cq_template_select_i8_ll\("], [r"@cqrt_qram_"]),
    "hl_angle": ([r"load double, ptr %cq\.hostptr", r"@cqrt_ry_i1_controlled\(i32 %\d+, i32 %\d+, double %"],
                 [r"@cqrt_qram_", r"qangle"]),
    "hl_oob": ([r"select i1 %cq\.hostin, ptr %\d+, ptr @__cq_zero\.i32"], [r"@cqrt_qram_"]),
}
# Rule 20 (c) (cq-q4yi5): entry -> (patterns that must occur, patterns that must not) in its lowered body.
HOSTGLOBAL = {
    "hg_host": ([r"@cqrt_ry_i1_controlled\(i32 %\d+, i32 %\d+, double %"], [r"@cqrt_qram_", r"qangle"]),
    "hg_rail": ([r"@cqrt_qram_load_f64"], []),
    "hg_pred": ([r"@cqrt_qram_store_f64_hl_controlled\(", r"@cqrt_qram_load_f64"], []),
    "hg_ctl": ([r"@cqrt_qram_load_f64"], []),
    "hg_twin": ([], [r"@cqrt_qram_"]),   # rd_i's result is kept or its twin runs before the plain store (§6 decides)
}
# Rule 20 (d) (cq-tx88t): (probe, function) -> (patterns that must occur, patterns that must not).
ARGV_BUS = [r"@cqrt_qram_load_i64", r"@__cq_pointer\("]
ARGV = {
    ("argvhost", "main"): ([r"call i32 @atoi\(ptr", r"call i64 @strtol\(ptr", r"call i32 @__cq_argv_in\(ptr"], ARGV_BUS),
    ("argvhost", "av_parse"): ([r"load i8, ptr"], [r"@cqrt_qram_"]),
    ("argvdemote", "main"): ([r"@cqrt_qram_load_i64"], []),
}
# Rule 5 In-place form under a quantum predicate (cq-eo3vg): entry -> (patterns that must occur, patterns that must not).
# At a classical address the controlled gate acts on the cell handle (cq-iyl1a).
CELL_RY = r"(%\d+) = call i32 @cqrt_cell_i1\(i32 %\d+, i64 %\d+\)\n\s*call void @cqrt_ry_i1_controlled\(i32 %\d+, i32 \1, "
INPLACE_PRED = {
    "ipp_classical": ([CELL_RY], [r"@cqrt_qram_swap_", r"@cqrt_qram_load_"]),
    "ipp_samecell": ([r"@cqrt_qram_load_i1_hl\(", CELL_RY + r"[^\n]*\n\s*call void @cqrt_qram_load_i1_hl_unc\("],
                     [r"@cqrt_qram_swap_"]),
    "ipp_rail": ([r"@cqrt_qram_swap_i1_controlled\(i32 %\d+, i32 %\d+, i32 %\d+, i32 (%\d+)\)\n\s*call void "
                  r"@cqrt_ry_i1_controlled\(i32 %\d+, i32 \1, "], [r"@cqrt_qram_swap_i1_hl\("]),
}
# Rule 9 (cq-eo3vg): entry -> (patterns that must occur, patterns that must not).
LOADRELAX = {
    "lr_all": ([r"(%\d+) = call i32 @cqrt_cell_i1\(i32 %\d+, i64 %\d+\)\n\s*call void @cqrt_not_i1\(i32 \1\)"],
               [r"@cqrt_qram_load_"]),
    "lr_store": ([r"@cqrt_qram_load_i8_hl_controlled\(", r"@cqrt_qram_store_i8_hl_controlled\("],
                 [r"@cqrt_qram_load_i8_hl\("]),
}
# Rules 5, 9, 20 at a classical address, the cell handle (cq-iyl1a): entry -> (patterns that must occur, must not).
CELL_GATE = r"(%\d+) = call i32 @cqrt_cell_{w}\(i32 %\d+, i64 %\d+\)\n\s*call void @cqrt_{g}\("
CELL_MEASURE = r"(%\d+) = call i32 @cqrt_cell_i1\([^\n]*\n\s*%\d+ = call i1 @cqrt_measure_i1\(i32 \1\)"
NO_BUS = [r"@cqrt_qram_load_", r"@cqrt_qram_swap_"]
DATA_AT = r"call void @__cq_data\(i32 (%\d+)\)\n\s*call void @cqrt_qram_{op}\(i32 %\d+, i64 [^\n]*, i32 \1\)"
CELL = {
    "ce_inplace": ([CELL_GATE.format(w="i1", g="ry_i1") + r"i32 \1, ", CELL_MEASURE], NO_BUS),
    "ce_add": ([CELL_GATE.format(w="i32", g="add_i32") + r"i32 %\d+, i32 \1\)\n\s*call void @cqrt_xorc_i32\(i32 \1, i32 6\)"],
               NO_BUS),
    # the add under the predicate is the composite: its swaps stay, uncontrolled at a classical address
    "ce_pred": ([CELL_RY, r"@cqrt_qram_swap_i32_hl\("], [r"@cqrt_qram_swap_\w+_controlled\(", r"@cqrt_qram_load_"]),
    "ce_load": ([r"(%\d+) = call i32 @cqrt_cell_i1\([^\n]*\n(?:[^\n]*\n)*?\s*(%\d+) = call i32 @cqrt_cell_i1\([^\n]*\n\s*"
                 r"%\d+ = call i32 @cq_template_\w+_i1\(i32 \1, i32 \2\)"], NO_BUS),
    "ce_stale": ([r"(%\d+) = call i32 @cqrt_qram_load_i1_hl\([^\n]*\n\s*(%\d+) = call i32 @cqrt_cell_i1\([^\n]*\n\s*"
                  r"call void @cqrt_ry_i1\(i32 \2, [^\n]*\n\s*call void @cqrt_rz_i1\(i32 \1, [^\n]*\n\s*"
                  r"call void @cqrt_qram_load_i1_hl_unc\(i32 \1, "], [r"@cqrt_qram_swap_"]),
    "ce_store": ([r"(%\d+) = call i32 @cqrt_qram_load_i8_hl\([^\n]*\n(?:[^\n]*\n)*?\s*call void @cqrt_qram_store_i8_hl\([^)]*, i32 \1\)"],
                 [r"@cqrt_qram_swap_"]),
    "ce_invert": ([r"@cqrt_invert_begin\(\)(?:[^\n]*\n)*?\s*" + CELL_GATE.format(w="i1", g="ry_i1") +
                   r"i32 \1, (?:[^\n]*\n)*?\s*call void @cqrt_invert_end\(\)"], NO_BUS),
    "ce_callee": ([r"call fastcc void @__cq_q_rot_\w+_ctl\(", r"call fastcc void @__cq_q_rd_\w+_unc\("], NO_BUS),
    # rule 20 Data at a classical address (cq-q4ykp): the computed long stored is announced, the pointer is not
    "ce_data": ([DATA_AT.format(op="store_i64_hl").replace(r"i64 [^\n]*", r"i64 [^\n]*@L, [^\n]*")],
                [r"@__cq_data\([^\n]*\n\s*call void @cqrt_qram_store_i64_hl\([^\n]*@P, "]),
}
# ce_pred's composite update at a classical address announces the rail it swaps back; ce_add's cell form has no rail
CELL["ce_pred"][0].append(DATA_AT.format(op="swap_i32_hl"))
CELL["ce_add"][1].append(r"(%\d+) = call i32 @cqrt_cell_i32\((?:[^\n]*\n)*?\s*call void @__cq_data\(i32 \1\)")
# cq-xdp8z: the in-place form with changes, its zext read outside the chain; T[idx] read after the next form's store
CELL_READER = {"cr_reader": ([CELL_GATE.format(w="i1", g="ry_i1") + r"i32 \1, ", DECODE := r"@cq_template_and_i1\("],
                             [r"@cqrt_qram_load_i8\("])}   # T[idx]: the constant-table lookup (cq-xdp8z), no bus load
# cq-xdp8z, cq-810fs (SPEC_ISSUES: rule 20 constant tables): entry -> (must, must not) in its lowered body.
SEVEN_ANDS = r"(?:@cq_template_and_i1\((?:.|\n)*?){7}"   # cq-jms5y: more than 2^3 - 2 and_i1, the index not bounded by 8
NARROW = r"@cq_template_\w+_i[2-7][_(]"                 # cq-88mxy: a template at a width the module has none of
TABLES = {
    "tb_one": ([DECODE], [r"@cqrt_qram_load_i8\("]),
    "tb_two": ([DECODE], [r"@cqrt_qram_load_i8\("]),
    "tb_loop": ([DECODE], [r"@cqrt_qram_load_i16\(", r"@cqrt_push\(i32 %\d+\)"]),   # trip flags are %from
    "tb_inv": ([DECODE, r"@cqrt_invert_begin\("], [r"@cqrt_qram_load_i8\("]),
    "tb_bound": ([DECODE], [r"@cqrt_qram_load_i8\(", SEVEN_ANDS]),
    "tb_narrow": ([DECODE], [r"@cqrt_qram_load_i8\(", SEVEN_ANDS, NARROW]),
    "tb_extent": ([DECODE], [r"@cqrt_qram_load_i8\(", SEVEN_ANDS]),
    "tb_sel": ([r"@cq_template_select_i8_ll\("], [r"@cqrt_qram_load_i8\(", r"select_i64"]),
}
# The callees of ce_callee at a classical index: rot in place on the cell handle (its _ctl clone controlled), rd and its
# twin reading two cell handles.
CELL_CALLEES = {
    "rot": [CELL_GATE.format(w="i1", g="ry_i1") + r"i32 \1, "],
    "__cq_q_rot_000_ctl": [CELL_GATE.format(w="i1", g="ry_i1_controlled") + r"i32 %\d+, i32 \1, "],
    "rd": [r"%\d+ = call i32 @cq_template_xor_i1\(i32 (%\d+), i32 (%\d+)\)"],
    "__cq_q_rd_00_unc": [r"call void @cqrt_copy_i1\("],
}
SURFACE = re.compile(r"call [^@]*@(cq_theta_\w+|cq_measure_\w+|cq_phi|__cq_invert_\w+)\(")


def body(module, fn):
    m = re.search(r"^define [^\n]*@" + re.escape(fn) + r"\(.*?^}", module, re.S | re.M)
    return m.group(0) if m else ""


def lower(a, src, out, *flags):
    r = subprocess.run([a.opt, f"-load-pass-plugin={a.plugin}", "-passes=cq-lower", *flags, "-S", str(src), "-o", str(out)],
                       capture_output=True, text=True)
    if r.returncode:
        return "cq-lower: " + r.stderr.strip()
    v = subprocess.run([a.opt, f"-load-pass-plugin={a.plugin}", "-passes=cq-verify", "-disable-output", str(out)],
                       capture_output=True, text=True)
    return "cq-verify: " + v.stderr.strip() if v.returncode else None




def check_k2(a):
    bad = []
    src = PROBES / "k2.O1.ll"

    def bodies(*flags):
        out = OUT / "k2.lowered.ll"
        e = lower(a, src, out, *flags)
        if e:
            bad.append(e)
            return None
        return out.read_text()

    t = bodies()
    if t:
        # CQ_K2(k_used, 32) over the default; the overflow predicate kept with no _unc.
        for fn, k in (("k_used", 32), ("k_plain", 4096)):
            b = body(t, fn)
            if f"@__cq_alloc(i64 {k}, i64 16)" not in b or f"icmp_ugt_i64_hl(i32 %" not in b or "icmp_ugt_i64_hl_unc" in b:
                bad.append(f"{fn}: not K2 = {k} with a kept n > K2")
        b = body(t, "k_len")
        if "icmp eq i64 %" not in b or ", 4096\n" not in b:
            bad.append("k_len: the copy's trip bound is not K2 = 4096")
        b = body(t, "k_len_bound")
        if ", 7\n" not in b or "i64 4096" in b:
            bad.append("k_len_bound: the copy's trip bound is not B = 7, with no overflow predicate")
        b = body(t, "k_len_pred")
        # cq-fti6: the kept overflow is (n > K2) & c, the raw compare undone before the load loop
        if not re.search(r"(?s)icmp_ugt_i64_hl\(i32 %\d+, i64 4096\).*?@cqrt_and_i1\(.*?icmp_ugt_i64_hl_unc\(i32 %\d+, i32 %\d+, i64 4096\)", b):
            bad.append("k_len_pred: the kept overflow is not (n > K2) & c with the raw compare undone")
        b = body(t, "k_align")
        if "@__cq_alloc(i64 64, i64 4096)" not in b:
            bad.append("k_align: a rail alignment is not K2 rounded up to a power of two")
    t = bodies("-cq-k2-default=100")
    if t:
        b = body(t, "k_plain")
        if "@__cq_alloc(i64 100, i64 16)" not in b:
            bad.append("-cq-k2-default does not reach k_plain")
        if "@__cq_alloc(i64 32, i64 16)" not in body(t, "k_used"):
            bad.append("CQ_K2 does not win over -cq-k2-default")
        if "@__cq_alloc(i64 64, i64 128)" not in body(t, "k_align"):
            bad.append("k_align: K2 = 100 does not round up to 128")
    t = bodies("-cq-k2=k_used=64", "-cq-k2-default=100")
    if t and "@__cq_alloc(i64 64, i64 16)" not in body(t, "k_used"):
        bad.append("-cq-k2 does not win over CQ_K2")
    return bad


def check_inplace(a):
    failures = 0
    for name, entries in INPLACE.items():
        chosen = [fn for fn in entries if not a.entry or fn in a.entry]
        if not chosen:
            continue
        src, lowered = PROBES / f"{name}.O1.ll", OUT / f"{name}.lowered.ll"
        e = lower(a, src, lowered)
        if e:
            print(f"FAIL {name}: {e}")
            failures += len(chosen)
            continue
        text = lowered.read_text()
        for fn in chosen:
            b = body(text, fn)
            why = []
            if not b:
                why.append("no lowered body")
            if SURFACE.search(b):
                why.append("a CQ.h surface call is left")
            if has_form(b) != entries[fn]:
                why.append("the form " + ("is missing" if entries[fn] else "is there"))
            c = subprocess.run([sys.executable, "-m", "cqcheck", "user", "--o1", str(src), "--lowered", str(lowered),
                                "--entry", fn, "--light"], capture_output=True, text=True, cwd=ROOT / "checker")
            if c.returncode or "PASS" not in c.stdout + c.stderr:
                why.append("§6 against the C program: " + ((c.stdout + c.stderr).strip().splitlines() or ["?"])[-1][:400])
            print(("FAIL " if why else "ok   ") + fn + ("" if not why else ": " + "; ".join(why)))
            failures += bool(why)
    return failures


def check_hostload(a, name="hostload", table=HOSTLOAD):
    failures = 0
    chosen = [fn for fn in table if not a.entry or fn in a.entry]
    if not chosen:
        return 0
    src, lowered = PROBES / f"{name}.O1.ll", OUT / f"{name}.lowered.ll"
    e = lower(a, src, lowered)
    if e:
        print(f"FAIL {name}: {e}")
        return len(chosen)
    text = lowered.read_text()
    for fn in chosen:
        must, mustnot = table[fn]
        b = body(text, fn)
        why = [] if b else ["no lowered body"]
        why += [f"no {p}" for p in must if not re.search(p, b)]
        why += [f"has {p}" for p in mustnot if re.search(p, b)]
        c = subprocess.run([sys.executable, "-m", "cqcheck", "user", "--o1", str(src), "--lowered", str(lowered),
                            "--entry", fn, "--light"], capture_output=True, text=True, cwd=ROOT / "checker")
        if c.returncode or "PASS" not in c.stdout + c.stderr:
            why.append("§6 against the C program: " + ((c.stdout + c.stderr).strip().splitlines() or ["?"])[-1][:400])
        print(("FAIL " if why else "ok   ") + fn + ("" if not why else ": " + "; ".join(why)))
        failures += bool(why)
    return failures


def check_argv(a):
    failures = 0
    for probe in ("argvhost", "argvdemote"):
        if a.entry and probe not in a.entry:
            continue
        src, lowered = PROBES / f"{probe}.O1.ll", OUT / f"{probe}.lowered.ll"
        e = lower(a, src, lowered)
        if e:
            print(f"FAIL {probe}: {e}")
            failures += 1
            continue
        text = lowered.read_text()
        for (pr, fn), (must, mustnot) in ARGV.items():
            if pr != probe:
                continue
            b = body(text, fn)
            why = [] if b else ["no lowered body"]
            why += [f"no {p}" for p in must if not re.search(p, b)]
            why += [f"has {p}" for p in mustnot if re.search(p, b)]
            print(("FAIL " if why else "ok   ") + f"{probe}:{fn}" + ("" if not why else ": " + "; ".join(why)))
            failures += bool(why)
    return failures


def check_cell_callees(a):
    """cq-iyl1a: the callees of ce_callee (lowered by check_hostload's run of cell.O1.ll) hold the cell handle forms and
    no bus access."""
    if a.entry and "ce_callee" not in a.entry:
        return 0
    text = (OUT / "cell.lowered.ll").read_text()
    failures = 0
    for fn, must in CELL_CALLEES.items():
        b = body(text, fn)
        why = [] if b else ["no lowered body"]
        why += [f"no {p}" for p in must if not re.search(p, b)]
        why += [f"has {p}" for p in NO_BUS if re.search(p, b)]
        if fn.startswith("rd") or fn.endswith("rd_00_unc"):
            why += [] if len(re.findall(r"@cqrt_cell_i1\(", b)) == 2 else ["not two cell handles"]
        print(("FAIL " if why else "ok   ") + fn + ("" if not why else ": " + "; ".join(why)))
        failures += bool(why)
    return failures


def check_nobuiltin(a):
    failures = 0
    chosen = [fn for fn in NOBUILTIN if not a.entry or fn in a.entry]
    if not chosen:
        return 0
    src, lowered = PROBES / "alloc_nobuiltin.O1.ll", OUT / "alloc_nobuiltin.lowered.ll"
    e = lower(a, src, lowered)
    if e:
        print(f"FAIL alloc_nobuiltin: {e}")
        return len(chosen)
    text = lowered.read_text()
    for fn in chosen:
        b = body(text, fn)
        why = []
        if not b:
            why.append("no lowered body")
        if SURFACE.search(b):
            why.append("a CQ.h surface call is left")
        why += [f"no {ALLOC % sa}" for sa in NOBUILTIN[fn] if not re.search(ALLOC % sa, b)]
        if re.search(r"call [^@]*@(malloc|calloc|realloc|free)\(", b):
            why.append("a host allocation call is left")
        c = subprocess.run([sys.executable, "-m", "cqcheck", "user", "--o1", str(src), "--lowered", str(lowered),
                            "--entry", fn, *cqtest.light()], capture_output=True, text=True, cwd=ROOT / "checker")
        if c.returncode or "PASS" not in c.stdout + c.stderr:
            why.append("§6 against the C program: " + ((c.stdout + c.stderr).strip().splitlines() or ["?"])[-1][:400])
        print(("FAIL " if why else "ok   ") + fn + ("" if not why else ": " + "; ".join(why)))
        failures += bool(why)
    return failures


def check_calloc(a):
    failures = 0
    chosen = [fn for fn in CALLOC if not a.entry or fn in a.entry]
    if not chosen:
        return 0
    src, lowered = PROBES / "calloc_exact.O1.ll", OUT / "calloc_exact.lowered.ll"
    e = lower(a, src, lowered)
    if e:
        print(f"FAIL calloc_exact: {e}")
        return len(chosen)
    text = lowered.read_text()
    for fn in chosen:
        b = body(text, fn)
        why = [] if b else ["no lowered body"]
        why += [f"no {p}" for p in CALLOC[fn] if not re.search(p, b)]
        c = subprocess.run([sys.executable, "-m", "cqcheck", "user", "--o1", str(src), "--lowered", str(lowered),
                            "--entry", fn, *cqtest.light()], capture_output=True, text=True, cwd=ROOT / "checker")
        if c.returncode or "PASS" not in c.stdout + c.stderr:
            why.append("§6 against the C program: " + ((c.stdout + c.stderr).strip().splitlines() or ["?"])[-1][:400])
        print(("FAIL " if why else "ok   ") + fn + ("" if not why else ": " + "; ".join(why)))
        failures += bool(why)
    return failures


def main():
    global OUT
    ap = argparse.ArgumentParser()
    ap.add_argument("--plugin", required="--list" not in sys.argv)
    ap.add_argument("--opt", required="--list" not in sys.argv)
    ap.add_argument("--entry", action="append")
    cqtest.add_args(ap)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    # under ctest: each entry with a §6 run is a unit (this runner's --entry filter, its outputs in a directory of its
    # own); the rest is K2 and the argv probes (structural)
    names = list(dict.fromkeys([*[fn for t in INPLACE.values() for fn in t], *HOSTLOAD, *INPLACE_PRED, *LOADRELAX, *CELL,
                                *CELL_READER, *TABLES, *HOSTGLOBAL, *NOBUILTIN, *CALLOC, *ENTRIES]))
    if a.list:
        print("\n".join(names))
        return 0
    if a.unit:
        if a.unit not in names:
            raise SystemExit(f"no unit {a.unit} (reconfigure: the unit list changed?)")
        a.entry = [a.unit]
        OUT = cqtest.unit_out(a, OUT, a.unit)
        return run_entries(a)
    failures = 0
    for why in check_k2(a):
        print("FAIL k2: " + why)
        failures += 1
    failures += check_argv(a)
    if a.rest:
        print("FAILED" if failures else "ok")
        return 1 if failures else 0
    return 1 if run_entries(a) or failures else 0


def run_entries(a):
    """Every check of the entries a.entry names (all when None) but K2 and argv."""
    failures = 0
    failures += check_inplace(a)
    failures += check_hostload(a)
    failures += check_hostload(a, "inplace_pred", INPLACE_PRED)
    failures += check_hostload(a, "loadrelax", LOADRELAX)
    failures += check_hostload(a, "cell", CELL)
    failures += check_hostload(a, "cell_reader", CELL_READER)
    failures += check_hostload(a, "tables", TABLES)
    failures += check_hostload(a, "hostglobal", HOSTGLOBAL)
    failures += check_cell_callees(a)
    failures += check_nobuiltin(a)
    failures += check_calloc(a)
    src, lowered = PROBES / "alloc.O1.ll", OUT / "alloc.lowered.ll"
    e = lower(a, src, lowered)
    if e:
        print("FAIL " + e)
        return 1
    text = lowered.read_text()
    for fn, (must, mustnot) in ENTRIES.items():
        if a.entry and fn not in a.entry:
            continue
        b = body(text, fn)
        why = []
        if not b:
            why.append("no lowered body")
        if SURFACE.search(b):
            why.append("a CQ.h surface call is left")
        why += [f"no {p}" for p in must if not re.search(p, b)]
        why += [f"has {p}" for p in mustnot if re.search(p, b)]
        c = subprocess.run([sys.executable, "-m", "cqcheck", "user", "--o1", str(src), "--lowered", str(lowered),
                            "--entry", fn, "--samples", "40"], capture_output=True, text=True, cwd=ROOT / "checker")
        if c.returncode or "PASS" not in c.stdout + c.stderr:
            why.append("§6 against the C program: " + ((c.stdout + c.stderr).strip().splitlines() or ["?"])[-1][:400])
        print(("FAIL " if why else "ok   ") + fn + ("" if not why else ": " + "; ".join(why)))
        failures += bool(why)
    print("FAILED" if failures else "ok")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
