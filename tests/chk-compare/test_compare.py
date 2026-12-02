"""Unit tests of checker/cqcheck/compare.py on synthetic RunResults (bead cq-w0-chk-compare).

Two i1 registers a, b (handles of the side's choosing) seeded exhaustively: samples s = 0..3 with
a = s & 1, b = s >> 1. Every case states which §6 clause decides it.
"""
import dataclasses
import os
import struct
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "checker"))

from cqcheck.contracts import DriverSpec, RunResult  # noqa: E402
from cqcheck.compare import classical_key_from_driver  # noqa: E402
from cqcheck.compare import compare as _compare  # noqa: E402


class _C:
    def __init__(self, reasons):
        self.reasons = reasons
        self.equal = not reasons


def compare(ours, other, key, against):
    """The frozen compare(ours, other, against) -> List[str], with the optional classical key."""
    reasons = _compare(ours, other, against, classical_key=key)
    assert isinstance(reasons, list)
    return _C(reasons)

PI = 3.141592653589793


def ang(x):
    return hex(struct.unpack("<Q", struct.pack("<d", x))[0])


def ry(h, theta, ctl=(), ctlv=()):
    return {"ev": "ry", "h": h, "theta": ang(theta), "ctl": list(ctl), "ctlv": list(ctlv)}


def ryq(h, a, aval, ctl=(), ctlv=()):
    return {"ev": "ry_qangle", "h": h, "a": a, "aval": ang(aval), "ctl": list(ctl), "ctlv": list(ctlv)}


def ph(f, fv, theta):
    return {"ev": "phase", "f": f, "fv": int(fv), "theta": ang(theta)}


def phq(a, aval, ctl=(), ctlv=()):
    return {"ev": "phase_qangle", "a": a, "aval": ang(aval), "ctl": list(ctl), "ctlv": list(ctlv)}


def keep(h, v, w="i1", role="frozen"):
    return {"h": h, "w": w, "v": hex(v), "role": role}


def run(side, s, rots, kept, clean=(), outputs=None, measured=(), violations=()):
    return RunResult(side=side, sample={"call": 0, "args": [s & 1, s >> 1]}, outputs=outputs or {},
                     measured=list(measured), rotations=list(rots), kept=list(kept), clean=list(clean),
                     violations=list(violations))


def side(name, build, samples=range(4)):
    """build(a, b, s) -> dict(rots=…, kept=…, …) for one sample."""
    return [run(name, s, **build(s & 1, s >> 1, s)) for s in samples]


DRIVER = DriverSpec(example="t", protos=[], setup="",
                    calls=[{"fn": "f", "args": [{"ctype": "bool", "quantum": True},
                                                {"ctype": "bool", "quantum": True}]}])
QKEY = classical_key_from_driver(DRIVER)
# the same samples where b is a classical argument
CDRIVER = DriverSpec(example="t", protos=[], setup="",
                     calls=[{"fn": "f", "args": [{"ctype": "bool", "quantum": True},
                                                 {"ctype": "bool", "quantum": False}]}])
CKEY = classical_key_from_driver(CDRIVER)


def ref_ab(extra=()):
    """Reference: Ry(1.0) on a (h=1), Ry(2.0) on b (h=2), then a phase on the flag a&b."""
    return lambda a, b, s: dict(rots=[ry(1, 1.0), ry(2, 2.0), ph(7, a & b, 0.5)] + list(extra),
                                kept=[keep(1, a), keep(2, b)], clean=[{"h": 7, "v": "0x0", "known": 1}])


class Equalities(unittest.TestCase):
    def ok(self, ours, ref, key=QKEY, oracle="ref"):
        c = compare(ours, ref, key, oracle)
        self.assertTrue(c.equal, c.reasons)

    def bad(self, ours, ref, needle, key=QKEY, oracle="ref"):
        c = compare(ours, ref, key, oracle)
        self.assertFalse(c.equal)
        self.assertTrue(any(needle in r for r in c.reasons), c.reasons)

    def test_identical(self):
        self.ok(side("o", ref_ab()), side("r", ref_ab()))

    # -- reordering
    def test_disjoint_reordering_accepted(self):
        ours = side("o", lambda a, b, s: dict(rots=[ry(2, 2.0), ry(1, 1.0), ph(7, a & b, 0.5)],
                                              kept=[keep(1, a), keep(2, b)]))
        self.ok(ours, side("r", ref_ab()))

    def test_phase_moves_past_independent_ry(self):
        # P on flag a commutes with Ry on b: its predicate does not depend on b
        ref = side("r", lambda a, b, s: dict(rots=[ry(1, 1.0), ph(7, a, 0.5), ry(2, 2.0)],
                                             kept=[keep(1, a), keep(2, b)]))
        ours = side("o", lambda a, b, s: dict(rots=[ry(1, 1.0), ry(2, 2.0), ph(9, a, 0.5)],
                                              kept=[keep(1, a), keep(2, b)]))
        self.ok(ours, ref)

    def test_overlapping_reordering_rejected(self):
        # P(a&b) depends on b, so it does not commute with the Ry on b
        ours = side("o", lambda a, b, s: dict(rots=[ry(1, 1.0), ph(7, a & b, 0.5), ry(2, 2.0)],
                                              kept=[keep(1, a), keep(2, b)]))
        self.bad(ours, side("r", ref_ab()), "rotation list differs")

    def test_same_target_reordering_rejected(self):
        ref = side("r", lambda a, b, s: dict(rots=[ry(1, 1.0), ry(1, 2.0)], kept=[keep(1, a)]))
        ours = side("o", lambda a, b, s: dict(rots=[ry(1, 2.0), ry(1, 1.0)], kept=[keep(1, a)]))
        self.bad(ours, ref, "rotation list differs")

    def test_controlled_ry_does_not_pass_its_control(self):
        # Ry(b) controlled by a, Ry on a: the controlled gate reads a, the order is fixed
        ref = side("r", lambda a, b, s: dict(rots=[ry(2, 1.0, [1], [a]), ry(1, 2.0)], kept=[keep(1, a), keep(2, b)]))
        ours = side("o", lambda a, b, s: dict(rots=[ry(1, 2.0), ry(2, 1.0, [1], [a])], kept=[keep(1, a), keep(2, b)]))
        self.bad(ours, ref, "rotation list differs")

    # -- commutation, owner ruling cq-vrwm (CR §6 item 2 amended): an Ry is ordered against a gate
    # acting on its target or non-diagonal on one of its controls; a phase not reading its target
    # commutes with it
    def test_ry_commutes_with_phase_on_its_control(self):
        # (each test rotates a first: a predicate is read over registers, the Ry targets)
        # 125/133: Ry(b) controlled by a, and a phase on a: both diagonal on a, either order
        def mk(first):
            return lambda a, b, s: dict(rots=[ry(1, 3.0)] + [ry(2, 1.0, [1], [a]), ph(7, a, 0.5)][::1 if first else -1],
                                        kept=[keep(1, a), keep(2, b)])
        self.ok(side("o", mk(True)), side("r", mk(False)))
        self.ok(side("o", mk(False)), side("r", mk(True)))

    def test_ry_ordered_against_phase_reading_its_target(self):
        # the phase's predicate a&b reads b, the Ry's target: the order is fixed
        def mk(first):
            return lambda a, b, s: dict(rots=[ry(1, 3.0)] + [ry(2, 1.0, [1], [a]), ph(7, a & b, 0.5)][::1 if first else -1],
                                        kept=[keep(1, a), keep(2, b)])
        self.bad(side("o", mk(True)), side("r", mk(False)), "rotation list differs")
        self.bad(side("o", mk(False)), side("r", mk(True)), "rotation list differs")

    def test_ry_ordered_against_nondiagonal_gate_on_its_control(self):
        # Ry(b) controlled by a, and an (uncontrolled) Ry on a: non-diagonal on the control
        def mk(first):
            return lambda a, b, s: dict(rots=[ry(1, 3.0)] + [ry(2, 1.0, [1], [a]), ry(1, 2.0)][::1 if first else -1],
                                        kept=[keep(1, a), keep(2, b)])
        self.bad(side("o", mk(True)), side("r", mk(False)), "rotation list differs")
        self.bad(side("o", mk(False)), side("r", mk(True)), "rotation list differs")

    def test_ry_commutes_with_phase_on_its_control_rail_sampled(self):
        # sampled group (not a full grid over a, b, c): support is conservative, so the phase reads
        # every varying register; a phase on the Ry's own control rail (handle 9) that
        # is a function of that control (here its negation, 125's else-arm phase) still commutes
        smp = [0, 1, 2, 3, 5, 6]          # c = s >> 2 does not cross a, b fully

        def mk(first, f, pred=lambda a, s: 1 - a):
            return lambda a, b, s: dict(
                rots=[ry(1, 3.0), ry(3, 0.5)] + [ry(2, 1.0, [9], [a]), ph(f, pred(a, s), 0.5)][::1 if first else -1],
                kept=[keep(1, a), keep(2, (s >> 1) & 1), keep(3, s >> 2)])
        self.ok(side("o", mk(True, 9), smp), side("r", mk(False, 9), smp))
        self.ok(side("o", mk(False, 9), smp), side("r", mk(True, 9), smp))
        # the same predicate on another rail: it reads 0 wherever the Ry fires, so the two commute (47494a170, cq-eo3vg:
        # the Ry is compared only where it fires); a predicate that reads b there fixes the order
        self.ok(side("o", mk(True, 8), smp), side("r", mk(False, 8), smp))
        b_ = lambda a, s: (s >> 1) & 1
        self.bad(side("o", mk(True, 8, b_), smp), side("r", mk(False, 8, b_), smp), "rotation list differs")

    def test_rys_sharing_only_a_control_commute(self):
        # two Ry on distinct targets b, c under the same control a: block-diagonal in a, commute
        def mk(first):
            return lambda a, b, s: dict(rots=[ry(1, 3.0)] + [ry(2, 1.0, [1], [a]), ry(3, 2.0, [1], [a])][::1 if first else -1],
                                        kept=[keep(1, a), keep(2, b), keep(3, 0)])
        self.ok(side("o", mk(True)), side("r", mk(False)))

    # -- rails
    def test_rail_renaming_accepted(self):
        ours = side("o", lambda a, b, s: dict(rots=[ry(41, 1.0), ry(40, 2.0), ph(3, a & b, 0.5)],
                                              kept=[keep(40, b), keep(41, a)]))
        self.ok(ours, side("r", ref_ab()))

    def test_renaming_is_a_bijection(self):
        # two Ry on one |0> rail are not one Ry on each of two |0> rails (same kept multiset)
        ref = side("r", lambda a, b, s: dict(rots=[ry(5, 1.0), ry(6, 1.0)], kept=[keep(5, 0), keep(6, 0)]))
        ours = side("o", lambda a, b, s: dict(rots=[ry(5, 1.0), ry(5, 1.0)], kept=[keep(5, 0), keep(6, 0)]))
        self.bad(ours, ref, "rotation list differs")

    def test_target_matched_by_value_function(self):
        # rotating b where the reference rotates a: same type, different value function
        ours = side("o", lambda a, b, s: dict(rots=[ry(2, 1.0), ry(1, 2.0), ph(7, a & b, 0.5)],
                                              kept=[keep(1, a), keep(2, b)]))
        self.bad(ours, side("r", ref_ab()), "rotation list differs")

    def test_angle_differs_rejected(self):
        ours = side("o", lambda a, b, s: dict(rots=[ry(1, 1.0), ry(2, 2.5), ph(7, a & b, 0.5)],
                                              kept=[keep(1, a), keep(2, b)]))
        self.bad(ours, side("r", ref_ab()), "rotation list differs")

    def test_zero_angle_is_no_gate(self):
        ours = side("o", lambda a, b, s: dict(rots=ref_ab()(a, b, s)["rots"] + [ry(1, 0.0), ph(3, a, -0.0)],
                                              kept=[keep(1, a), keep(2, b)]))
        self.ok(ours, side("r", ref_ab()))

    # -- phases (CR §6.2)
    def test_ccp_bracket_equals_flag_phase(self):
        # reference: and_i1(a, b, t) · rz_i1(t, θ) · and_i1 (t = rail 7, a fresh |0> flag, freed);
        # ours: the conjunction as a template result on rail 12, uncomputed and freed. Same e^{iθ·(a&b)}.
        ref = side("r", lambda a, b, s: dict(rots=[ry(1, 1.0), ry(2, 2.0), ph(7, a & b, 0.5)],
                                             kept=[keep(1, a), keep(2, b)], clean=[{"h": 7, "v": 0, "known": 1}]))
        ours = side("o", lambda a, b, s: dict(rots=[ry(1, 1.0), ry(2, 2.0), ph(12, a & b, 0.5)],
                                              kept=[keep(1, a), keep(2, b)],
                                              clean=[{"h": 12, "v": 0, "known": 1}, {"h": 11, "v": 0, "known": 1}]))
        self.ok(ours, ref)

    def test_controlled_rz_vs_p_rejected(self):
        # CRz(θ) on (a, t=b) = P(θ) on a&b times P(-θ/2) on a: a relative phase, never equal to CP
        ours = side("o", lambda a, b, s: dict(rots=[ry(1, 1.0), ry(2, 2.0), ph(7, a & b, 0.5), ph(1, a, -0.25)],
                                              kept=[keep(1, a), keep(2, b)]))
        self.bad(ours, side("r", ref_ab()), "rotation list differs")

    def test_phase_predicate_differs_rejected(self):
        ours = side("o", lambda a, b, s: dict(rots=[ry(1, 1.0), ry(2, 2.0), ph(7, a | b, 0.5)],
                                              kept=[keep(1, a), keep(2, b)]))
        self.bad(ours, side("r", ref_ab()), "rotation list differs")

    # -- phases compared as a total (CR §6 item 2, ruling 2026-11-01 on cq-u2mw, 117)
    @staticmethod
    def edges(extra=(), angles=(PI, PI, PI), mid=()):
        """Reference: per-edge phases on the pairwise-disjoint predicates a&b, a&!b, !a&b (117's
        per-exit-edge kickback), each after both Ry; `mid` goes between the first edge and the rest."""
        def build(a, b, s):
            ps = [ph(21, a & b, angles[0]), ph(22, a & (1 - b), angles[1]), ph(23, (1 - a) & b, angles[2])]
            return dict(rots=[ry(1, 1.0), ry(2, 2.0)] + ps[:1] + list(mid) + ps[1:] + list(extra),
                        kept=[keep(1, a), keep(2, b)])
        return build

    @staticmethod
    def or_phase(theta=PI, name="o"):
        """One phase on the OR of the edges (a conforming pass's rz_i1 on the block predicate)."""
        return side(name, lambda a, b, s: dict(rots=[ry(1, 1.0), ry(2, 2.0), ph(30, a | b, theta)],
                                               kept=[keep(1, a), keep(2, b)]))

    def test_phase_total_disjoint_or_accepted(self):
        # one phase on the OR of disjoint predicates = the per-edge phases of the same angle, either side
        self.ok(self.or_phase(), side("r", self.edges()))
        self.ok(side("o", self.edges()), self.or_phase(name="r"))
        self.ok(self.or_phase(0.5), side("r", self.edges(angles=(0.5, 0.5, 0.5))))

    def test_phase_total_split_differently_accepted(self):
        # P(a)·P(b) = P(a&b)^2 · P(a&!b) · P(!a&b) in total: 0.5·a + 0.5·b
        ours = side("o", lambda a, b, s: dict(rots=[ry(1, 1.0), ry(2, 2.0), ph(5, a, 0.5), ph(6, b, 0.5)],
                                              kept=[keep(1, a), keep(2, b)]))
        self.ok(ours, side("r", self.edges(angles=(1.0, 0.5, 0.5))))

    def test_phase_total_multiple_of_two_pi(self):
        # π + π on a&b is the identity there: the total agrees mod 2π
        ours = self.or_phase()
        ref = side("r", lambda a, b, s: dict(rots=[ry(1, 1.0), ry(2, 2.0), ph(21, a & b, PI), ph(24, a & b, PI),
                                                   ph(22, a & (1 - b), PI), ph(23, (1 - a) & b, PI)],
                                             kept=[keep(1, a), keep(2, b)]))
        self.bad(ours, ref, "phase totals differ")
        ours2 = side("o", lambda a, b, s: dict(rots=[ry(1, 1.0), ry(2, 2.0), ph(30, a ^ b, PI)],
                                               kept=[keep(1, a), keep(2, b)]))
        self.ok(ours2, ref)

    def test_phase_total_dropped_edge_rejected(self):
        # mutant: one edge's phase dropped from the reference (or ours)
        def dropped(a, b, s):
            r = self.edges()(a, b, s)
            r["rots"] = [g for g in r["rots"] if g.get("f") != 22]
            return r
        self.bad(self.or_phase(), side("r", dropped), "phase totals differ")
        self.bad(side("o", dropped), side("r", self.edges()), "phase totals differ")

    def test_phase_total_changed_angle_rejected(self):
        # mutant: one edge's angle changed, by a lot or by one ulp (a total that is 0 is 0 exactly)
        ulp = struct.unpack("<d", struct.pack("<Q", struct.unpack("<Q", struct.pack("<d", PI))[0] + 1))[0]
        for bad_angle in (PI / 2, ulp):
            self.bad(self.or_phase(), side("r", self.edges(angles=(PI, bad_angle, PI))), "phase totals differ")
        self.bad(self.or_phase(0.5), side("r", self.edges()), "phase totals differ")

    def test_phase_total_not_across_an_ry_it_reads(self):
        # an Ry on b between the reference's first edge and the rest: the edges read b, so the total
        # cannot be gathered on either side of it; with the Ry on a rail no edge reads, it can
        def ours(rail):
            return side("o", lambda a, b, s: dict(rots=[ry(1, 1.0), ry(2, 2.0), ry(rail, 0.7), ph(30, a | b, PI)],
                                                  kept=[keep(1, a), keep(2, b), keep(3, 0)]))

        def ref(rail):
            return side("r", lambda a, b, s: dict(
                rots=self.edges(mid=[ry(rail, 0.7)])(a, b, s)["rots"], kept=[keep(1, a), keep(2, b), keep(3, 0)]))
        self.ok(ours(3), ref(3))
        self.bad(ours(2), ref(2), "rotation list differs")

    def test_phase_total_angle_rail(self):
        # an angle-rail phase contributes its rail's value: rz_qangle on a|b with the rail reading π
        # equals the per-edge classical phases; a constant total of an angle rail is never global
        ours = side("o", lambda a, b, s: dict(rots=[ry(1, 1.0), ry(2, 2.0), phq(8, PI, [30], [a | b])],
                                              kept=[keep(1, a), keep(2, b)]))
        self.ok(ours, side("r", self.edges()))
        ours2 = side("o", lambda a, b, s: dict(rots=[ry(1, 1.0), ry(2, 2.0), phq(8, PI if a | b else 0.25, [], [])],
                                               kept=[keep(1, a), keep(2, b)]))
        self.bad(ours2, side("r", self.edges()), "phase totals differ")

    # -- global phases (CR §6, last paragraph)
    def test_global_phase_dropped_either_side(self):
        ours = side("o", ref_ab([ph(9, 1, 0.75)]))           # uncontrolled Rz = P up to this
        self.ok(ours, side("r", ref_ab()))
        self.ok(side("o", ref_ab()), side("r", ref_ab([ph(9, 1, 0.75)])))

    def test_global_phase_needs_constant_predicate(self):
        ours = side("o", lambda a, b, s: dict(rots=ref_ab()(a, b, s)["rots"] + [ph(9, b, 0.75)],
                                              kept=[keep(1, a), keep(2, b)]))
        self.bad(ours, side("r", ref_ab()), "rotation list differs")

    def test_global_phase_constant_once_classical_args_fixed(self):
        # predicate b: constant within each classical group when b is a classical argument ...
        ours = side("o", lambda a, b, s: dict(rots=ref_ab()(a, b, s)["rots"] + [ph(9, b, 0.75)],
                                              kept=[keep(1, a), keep(2, b)]))
        self.ok(ours, side("r", ref_ab()), key=CKEY)
        # ... and compared when b is quantum
        self.bad(ours, side("r", ref_ab()), "rotation list differs", key=QKEY)

    def test_global_phase_never_an_angle_rail(self):
        ours = side("o", lambda a, b, s: dict(rots=ref_ab()(a, b, s)["rots"] + [phq(8, 0.75)],
                                              kept=[keep(1, a), keep(2, b)]))
        self.bad(ours, side("r", ref_ab()), "rotation list differs")

    def test_global_phase_never_an_ry(self):
        ours = side("o", lambda a, b, s: dict(rots=ref_ab()(a, b, s)["rots"] + [ry(9, 0.75)],
                                              kept=[keep(1, a), keep(2, b), keep(9, 0)]))
        ref = side("r", lambda a, b, s: dict(rots=ref_ab()(a, b, s)["rots"],
                                             kept=[keep(1, a), keep(2, b), keep(9, 0)]))
        self.bad(ours, ref, "rotation list differs")

    def test_angle_rail_compared_by_value(self):
        mk = lambda d: side("o", lambda a, b, s: dict(rots=[ry(1, 1.0), ry(2, 2.0), ryq(1, 5, 0.25 + d * a, [2], [b])],
                                                      kept=[keep(1, a), keep(2, b)]))
        self.ok(mk(1.0), mk(1.0))
        self.bad(mk(1.0), mk(2.0), "rotation list differs")

    # -- permutation part
    def test_kept_multiset_extra_rejected(self):
        ours = side("o", lambda a, b, s: dict(rots=ref_ab()(a, b, s)["rots"],
                                              kept=[keep(1, a), keep(2, b), keep(9, (a + b) & 3, "i2", "garbage")]))
        self.bad(ours, side("r", ref_ab()), "kept on our side")

    def test_kept_multiset_missing_rejected(self):
        ref = side("r", lambda a, b, s: dict(rots=ref_ab()(a, b, s)["rots"],
                                             kept=[keep(1, a), keep(2, b), keep(9, a ^ b, "i1", "kept_entangled")]))
        ours = side("o", lambda a, b, s: dict(rots=ref_ab()(a, b, s)["rots"], kept=[keep(1, a), keep(2, b)],
                                              clean=[{"h": 9, "v": 0, "known": 1}]))
        self.bad(ours, ref, "not kept on our side")

    def test_kept_multiset_order_and_role_free(self):
        ref = side("r", lambda a, b, s: dict(rots=ref_ab()(a, b, s)["rots"],
                                             kept=[keep(1, a), keep(2, b), keep(9, a ^ b, "i1", "kept_entangled")]))
        ours = side("o", lambda a, b, s: dict(rots=ref_ab()(a, b, s)["rots"],
                                              kept=[keep(30, a ^ b, "i1", "garbage"), keep(2, b), keep(1, a)]))
        self.ok(ours, ref)

    def test_dirty_free_rejected(self):
        ours = side("o", lambda a, b, s: dict(rots=ref_ab()(a, b, s)["rots"], kept=[keep(1, a), keep(2, b)],
                                              clean=[{"h": 7, "v": hex(a & b), "known": 0}]))
        self.bad(ours, side("r", ref_ab()), "not in a known basis state")

    def test_known_seed_free_accepted(self):
        ours = side("o", lambda a, b, s: dict(rots=ref_ab()(a, b, s)["rots"], kept=[keep(1, a), keep(2, b)],
                                              clean=[{"h": 13, "v": "0x1", "known": 1}]))
        self.ok(ours, side("r", ref_ab()))

    def test_outputs_and_measurements(self):
        base = lambda out, m: side("x", lambda a, b, s: dict(rots=ref_ab()(a, b, s)["rots"], kept=[keep(1, a), keep(2, b)],
                                                             outputs={"ret": hex(out(a, b))},
                                                             measured=[{"h": 1, "w": "i1", "v": m(a, b)}]))
        good = base(lambda a, b: a + b, lambda a, b: a)
        self.ok(base(lambda a, b: a + b, lambda a, b: a), good)
        self.bad(base(lambda a, b: a ^ b, lambda a, b: a), good, "outputs")
        self.bad(base(lambda a, b: a + b, lambda a, b: b), good, "measurement 0 reads")

    def test_violation_rejected(self):
        ours = side("o", lambda a, b, s: dict(rots=ref_ab()(a, b, s)["rots"], kept=[keep(1, a), keep(2, b)],
                                              violations=[{"what": "unc residue", "h": 4}] if s == 3 else []))
        self.bad(ours, side("r", ref_ab()), "violations on our side")

    def test_empty_output_rejected(self):
        self.bad([], side("r", ref_ab()), "no run on our side")
        empty = side("o", lambda a, b, s: dict(rots=[], kept=[]))
        self.bad(empty, side("r", ref_ab()), "not kept on our side")

    def test_frozen_signature_without_classical_key(self):
        self.assertEqual(_compare(side("o", ref_ab()), side("r", ref_ab()), "ref"), [])
        self.assertEqual(_compare(side("o", ref_ab([ph(9, 1, 0.75)])), side("r", ref_ab()), "ref"), [])
        bad = side("o", lambda a, b, s: dict(rots=[ry(1, 1.0), ph(7, a & b, 0.5), ry(2, 2.0)],
                                             kept=[keep(1, a), keep(2, b)]))
        self.assertTrue(_compare(bad, side("r", ref_ab()), "ref"))
        self.assertTrue(_compare([], side("r", ref_ab()), "c"))

    def test_structure_varying_with_quantum_input_rejected(self):
        ours = side("o", lambda a, b, s: dict(rots=ref_ab()(a, b, s)["rots"] if a else ref_ab()(a, b, s)["rots"][:2],
                                              kept=[keep(1, a), keep(2, b)]))
        self.bad(ours, side("r", ref_ab()), "structure varies")


class COracle(unittest.TestCase):
    """oracle "c": rotations matched by site (§6.2 point by point)."""

    @staticmethod
    def csite(fn, site, kind, angle, reg=None):
        return {"ev": "site", "fn": fn, "site": site, "kind": kind, "angle": ang(angle),
                "reg": None if reg is None else hex(reg)}

    def c_side(self, extra=lambda a, b: []):
        return side("c", lambda a, b, s: dict(
            rots=[self.csite("f", 1, "theta", 1.0, a), self.csite("f", 2, "theta", 2.0, b)]
            + ([self.csite("f", 3, "phi", 0.5)] if a & b else []) + extra(a, b), kept=[]))

    def test_equal(self):
        c = compare(side("o", ref_ab()), self.c_side(), QKEY, "c")
        self.assertTrue(c.equal, c.reasons)

    def test_wrong_predicate(self):
        ours = side("o", lambda a, b, s: dict(rots=[ry(1, 1.0), ry(2, 2.0), ph(7, a | b, 0.5)],
                                              kept=[keep(1, a), keep(2, b)]))
        c = compare(ours, self.c_side(), QKEY, "c")
        self.assertFalse(c.equal)

    def test_missing_gate(self):
        ours = side("o", lambda a, b, s: dict(rots=[ry(1, 1.0), ph(7, a & b, 0.5)], kept=[keep(1, a), keep(2, b)]))
        c = compare(ours, self.c_side(), QKEY, "c")
        self.assertFalse(c.equal)
        self.assertTrue(any("C site f:2" in r for r in c.reasons), c.reasons)

    def test_wrong_register(self):
        ours = side("o", lambda a, b, s: dict(rots=[ry(2, 1.0), ry(1, 2.0), ph(7, a & b, 0.5)],
                                              kept=[keep(1, a), keep(2, b)]))
        self.assertFalse(compare(ours, self.c_side(), QKEY, "c").equal)

    def test_global_phi_either_side(self):
        c = compare(side("o", ref_ab()), self.c_side(lambda a, b: [self.csite("f", 4, "phi", 0.3)]), QKEY, "c")
        self.assertTrue(c.equal, c.reasons)
        c = compare(side("o", ref_ab([ph(9, 1, 0.3)])), self.c_side(), QKEY, "c")
        self.assertTrue(c.equal, c.reasons)

    def loop_c(self, a1=0.5, a2=0.5):
        """152's shape (bead cq-yonm): a two-trip loop whose body calls cq_phi (site f:5) on trip 1
        when a, on trip 2 when b. A skipped trip leaves no C reach, so on a=0, b=1 the site's first
        reach is trip 2's."""
        return side("c", lambda a, b, s: dict(
            rots=([self.csite("f", 5, "phi", a1)] if a else []) + ([self.csite("f", 5, "phi", a2)] if b else []),
            kept=[]))

    @staticmethod
    def loop_ours(p1, p2, a1=0.5, a2=0.5):
        return side("o", lambda a, b, s: dict(rots=[ph(21, p1(a, b), a1), ph(22, p2(a, b), a2)],
                                              kept=[keep(1, a), keep(2, b)]))

    def test_loop_site_matched_per_trip(self):
        c = compare(self.loop_ours(lambda a, b: a, lambda a, b: b), self.loop_c(), QKEY, "c")
        self.assertTrue(c.equal, c.reasons)
        c = compare(self.loop_ours(lambda a, b: a, lambda a, b: b, 0.5, 0.25), self.loop_c(0.5, 0.25), QKEY, "c")
        self.assertTrue(c.equal, c.reasons)

    def test_loop_site_wrong_trip_predicate_rejected(self):
        for p2 in (lambda a, b: a & b, lambda a, b: a | b, lambda a, b: 0):
            c = compare(self.loop_ours(lambda a, b: a, p2), self.loop_c(), QKEY, "c")
            self.assertFalse(c.equal)
        # each trip's angle stays with its trip
        c = compare(self.loop_ours(lambda a, b: a, lambda a, b: b, 0.25, 0.5), self.loop_c(0.5, 0.25), QKEY, "c")
        self.assertFalse(c.equal)
        self.assertTrue(any("f:5" in r for r in c.reasons), c.reasons)

    def test_dropped_global_phase_keeps_its_reach(self):
        # 152 (bead cq-7bvs): a loop's cq_phi site reached on every trip where its predicate holds; on
        # this group trip 1's phase fires at every sample, so it is a dropped global phase. Trip 2's
        # phase (on a) must take trip 2's reach, after the theta between them that reads a, not trip
        # 1's reach (the earliest), which would put it before that theta.
        c_side = side("c", lambda a, b, s: dict(
            rots=[self.csite("f", 1, "theta", 1.0, a), self.csite("f", 5, "phi", 0.5),
                  self.csite("f", 2, "theta", 2.0, a)] + ([self.csite("f", 5, "phi", 0.5)] if a else []),
            kept=[]))
        ours = side("o", lambda a, b, s: dict(
            rots=[ry(1, 1.0), ph(21, 1, 0.5), ry(1, 2.0), ph(22, a, 0.5)], kept=[keep(1, a), keep(2, b)]))
        c = compare(ours, c_side, QKEY, "c")
        self.assertTrue(c.equal, c.reasons)
        # the global phase taking a reach hides no difference: trip 2's phase missing, or on b
        for rots in ([ry(1, 1.0), ph(21, 1, 0.5), ry(1, 2.0)],
                     [ry(1, 1.0), ph(21, 1, 0.5), ry(1, 2.0), ph(22, 2, 0.5)]):
            ours = side("o", lambda a, b, s: dict(
                rots=[dict(r, fv=b) if r.get("fv") == 2 else r for r in rots], kept=[keep(1, a), keep(2, b)]))
            self.assertFalse(compare(ours, c_side, QKEY, "c").equal)

    def test_order_against_dependent_gate(self):
        # the C program puts the phase on a&b before the Ry on b; the lowered order reverses them
        c_first = side("c", lambda a, b, s: dict(
            rots=[self.csite("f", 1, "theta", 1.0, a)] + ([self.csite("f", 3, "phi", 0.5)] if a & b else [])
            + [self.csite("f", 2, "theta", 2.0, b)], kept=[]))
        c = compare(side("o", ref_ab()), c_first, QKEY, "c")
        self.assertFalse(c.equal)
        self.assertTrue(any("do not commute" in r for r in c.reasons), c.reasons)

    def test_order_ry_commutes_with_phase_on_its_control(self):
        # owner ruling cq-vrwm: C reaches phi(a) then theta(b) under a; lowered emits the controlled
        # Ry first. Diagonal on a, the phase does not read b: either order. A phase reading b: ordered.
        for reads_b, equal in ((False, True), (True, False)):
            c_side = side("c", lambda a, b, s: dict(
                rots=[self.csite("f", 1, "theta", 1.0, a)] + ([self.csite("f", 3, "phi", 0.5)] if (a & b if reads_b else a) else [])
                + ([self.csite("f", 2, "theta", 2.0, b)] if a else []), kept=[]))
            ours = side("o", lambda a, b, s: dict(
                rots=[ry(1, 1.0), ry(2, 2.0, [1], [a]), ph(7, a & b if reads_b else a, 0.5)], kept=[keep(1, a), keep(2, b)]))
            c = compare(ours, c_side, QKEY, "c")
            self.assertEqual(c.equal, equal, c.reasons)

    # cq-holz: 117's shape at a small size. Ry(pi/2) on four counting rails (site q:0), A on three
    # search rails (q:1), four blocks A^dag (a:1), a phase (a:2), A (a:3) on the search rails, then
    # per counting rail a phase (q:3) and Ry(pi/2) (q:4). Every phase is a dropped global phase (its
    # flag is 1 at every sample), and every Ry(pi/2) agrees with four theta sites in angle and
    # register. Searched together, each late failure of the Ry choices retried every combination of
    # the phases' optional reaches: past the node budget on an equal pair. The Ry gates and the
    # phases share no site and no rail, so they are matched apart.
    def counting(self, mutant=""):
        h, xs, nt, nb = PI / 2, [50, 51, 52], 4, 4

        def c_side(a, b, s):
            r = [self.csite("q", 0, "theta", h, 0) for _ in range(nt)] + [self.csite("q", 1, "theta", h, 0) for _ in xs]
            if mutant == "extra":        # a C reach no lowered gate can take
                r.append(self.csite("q", 9, "theta", 0.7, 0))
            for _ in range(nb):
                r += ([self.csite("a", 1, "theta", -h, 0) for _ in xs] + [self.csite("a", 2, "phi", PI)]
                      + [self.csite("a", 3, "theta", h, 0) for _ in xs])
            for _ in range(nt):
                r += [self.csite("q", 3, "phi", PI), self.csite("q", 4, "theta", h, 0)]
            return dict(rots=r, kept=[])

        def o_side(a, b, s):
            r = [ry(1 + t, h) for t in range(nt)] + [ry(x, h) for x in xs]
            for k in range(nb):
                r += [ry(x, -h) for x in xs] + [ph(100 + k, 1, PI)] + [ry(x, h) for x in xs]
            if mutant == "angle":        # the last block's A on the third search rail negated
                r[-1] = ry(xs[2], -h)
            if mutant == "order":        # the last block's A^dag on the first search rail after its A
                i = len(r) - 7
                r[i], r[i + 4] = r[i + 4], r[i]
            for t in range(nt):
                r += [ph(200 + t, 1, PI), ry(1 + t, h)]
            return dict(rots=r, kept=[keep(x, 0) for x in list(range(1, nt + 1)) + xs])

        return compare(side("o", o_side), side("c", c_side), QKEY, "c")

    def test_independent_parts_matched_apart(self):
        c = self.counting()
        self.assertTrue(c.equal, c.reasons)

    def test_independent_parts_mutants_rejected(self):
        for mutant, why in (("angle", "corresponds to no C site"), ("extra", "C site q:9"), ("order", "")):
            c = self.counting(mutant)
            self.assertFalse(c.equal, mutant)
            self.assertTrue(any(why in r for r in c.reasons), (mutant, c.reasons))


class LeakRule(unittest.TestCase):
    """CR §6 item 1 (47b0a38, ruling 2026-11-01 on cq-nyto; cq-tt2j), against "c": a rail live at exit
    is a frozen register, a measured value, an output, a result or a rule-kept rail; anything else
    FAILS. A rail in a known basis state is no leak (owner ruling 2026-11-01 on cq-tt2j)."""

    def c_side(self, loops=None):
        cs = COracle().c_side()
        if loops is not None:
            cs = [dataclasses.replace(r, outputs=dict(r.outputs, loops=loops)) for r in cs]
        return cs

    def ours(self, extra):
        return side("o", lambda a, b, s: dict(rots=[ry(1, 1.0), ry(2, 2.0), ph(7, a & b, 0.5)],
                                              kept=[keep(1, a), keep(2, b)] + extra(a, b)))

    @staticmethod
    def leak(h, v, w, role, known=False):
        return dict(keep(h, v, w, role), known=known)

    def test_kept_roles_pass(self):
        for role in ("measured", "abort", "tape", "tape_slot", "store_kept", "overtaken", "kept_entangled", "rule6_image"):
            c = compare(self.ours(lambda a, b: [self.leak(9, a ^ b, "i8", role)]), self.c_side(), QKEY, "c")
            self.assertTrue(c.equal, (role, c.reasons))

    def test_retired_roles_are_leaks(self):
        # the old model's rail handles in memory and QRAM blocks are gone: nothing keeps such a rail
        for role in ("qram_cell", "output"):
            c = compare(self.ours(lambda a, b: [self.leak(9, a ^ b, "i32", role)]), self.c_side(), QKEY, "c")
            self.assertFalse(c.equal, role)

    def test_k2_rail_is_structural(self):
        # rule 20's kept n > K2 is identified in the lowered program (role n>K2, cq-0ldab), not allowed per block the C
        # program allocated: a garbage i1 is a leak even where the C program allocated a rail-sized block
        rail = lambda role: (lambda a, b: [self.leak(9, a ^ b, "i1", role)])
        one = [dataclasses.replace(r, outputs=dict(r.outputs, k2=[[8, 4096]])) for r in self.c_side()]
        for cs in (self.c_side(), one):
            c = compare(self.ours(rail("n>K2")), cs, QKEY, "c")
            self.assertTrue(c.equal, c.reasons)
            self.assertFalse(compare(self.ours(rail("garbage")), cs, QKEY, "c").equal)

    def test_garbage_fails(self):
        # an entangled garbage rail its sources could still clean, left live (c8, c7)
        c = compare(self.ours(lambda a, b: [self.leak(9, a ^ b, "i64", "garbage")]), self.c_side(), QKEY, "c")
        self.assertFalse(c.equal)
        self.assertTrue(any("a leak; cq-tt2j" in r and "9 (i64" in r for r in c.reasons), c.reasons)

    def test_result_passes(self):
        c = compare(self.ours(lambda a, b: [dict(self.leak(9, a ^ b, "i64", "garbage"), result=True)]),
                    self.c_side(), QKEY, "c")
        self.assertTrue(c.equal, c.reasons)

    def test_known_basis_rail_passes(self):
        # owner ruling 2026-11-01: a seed never rotated, a rail only written from known values
        for ent in (self.leak(9, 5, "i32", "seed", known=True), self.leak(9, 5, "i32", "garbage", known=True)):
            c = compare(self.ours(lambda a, b: [ent]), self.c_side(), QKEY, "c")
            self.assertTrue(c.equal, (ent, c.reasons))

    def test_known_basis_switch(self):
        import cqcheck.compare as cmp
        old = cmp.LIVE_KNOWN_IS_LEAK
        cmp.LIVE_KNOWN_IS_LEAK = True
        try:
            c = compare(self.ours(lambda a, b: [self.leak(9, 5, "i32", "seed", known=True)]), self.c_side(), QKEY, "c")
            self.assertFalse(c.equal)
        finally:
            cmp.LIVE_KNOWN_IS_LEAK = old

    def test_rotated_seed_passes(self):
        c = compare(side("o", lambda a, b, s: dict(rots=[ry(1, 1.0), ry(2, 2.0), ph(7, a & b, 0.5)],
                                                   kept=[keep(1, a, role="seed"), keep(2, b)])),
                    self.c_side(), QKEY, "c")
        self.assertTrue(c.equal, c.reasons)

    def test_rule23_one_flags_rail(self):
        # the final flags rail is an output (rule 23); a second flags-lineage rail is a leak
        one = [self.leak(9, 0, "i32", "fenv_flags")]
        c = compare(self.ours(lambda a, b: one), self.c_side(), QKEY, "c")
        self.assertTrue(c.equal, c.reasons)
        c = compare(self.ours(lambda a, b: one + [self.leak(10, a, "i32", "fenv_mode")]), self.c_side(), QKEY, "c")
        self.assertTrue(c.equal, c.reasons)
        c = compare(self.ours(lambda a, b: one + [self.leak(10, a & b, "i32", "fenv_flags")]), self.c_side(), QKEY, "c")
        self.assertFalse(c.equal)
        self.assertTrue(any("a leak; cq-tt2j" in r and "fenv_flags" in r for r in c.reasons), c.reasons)

    def test_a_k_is_structural(self):
        # rule 14's kept a_K is identified in the lowered program (role a_K, cq-1leyz), kept whether or not any sample
        # caps its loop; a garbage i1 is a leak on an uncut sample even where the C oracle capped the loop elsewhere
        from cqcheck.compare import _leaks
        rec = [{"loop": "f:%7", "act": 0, "n": 2, "capped": False}]
        c = self.c_side(rec)[0]
        ak = self.ours(lambda a, b: [self.leak(9, 0, "i1", "a_K"), self.leak(10, 1, "i1", "a_K")])[0]
        self.assertEqual(_leaks("s", ak, c, False), [])
        o = self.ours(lambda a, b: [self.leak(9, 0, "i1", "garbage")])[0]
        self.assertTrue(_leaks("s", o, c, False))
        self.assertEqual(_leaks("s", o, c, True), [])   # a cut sample: activations past the cut are not recorded
        for cs in (self.c_side(rec), self.c_side()):
            self.assertTrue(compare(self.ours(lambda a, b: [self.leak(9, 0, "i1", "a_K")]), cs, QKEY, "c").equal)
            self.assertFalse(compare(self.ours(lambda a, b: [self.leak(9, 0, "i1", "garbage")]), cs, QKEY, "c").equal)


class FpModes(unittest.TestCase):
    """CR §2 NaN row (ruling 2026-10-27, bead cq-8dy): against "c" any NaN equals any NaN; against
    "ref" fp values are compared bit for bit. A NaN never equals a non-NaN in either mode."""

    def eq(self, ours, other, oracle):
        return compare(ours, other, QKEY, oracle)

    def modes(self, ours, other, c_equal, ref_equal):
        for oracle, want in (("c", c_equal), ("ref", ref_equal)):
            c = self.eq(ours, other, oracle)
            self.assertEqual(c.equal, want, (oracle, c.reasons))

    def out_sides(self, w, v_ours, v_other):
        o = side("o", lambda a, b, s: dict(rots=[], kept=[], outputs={"ret": {"w": w, "v": hex(v_ours)}}))
        r = side("x", lambda a, b, s: dict(rots=[], kept=[], outputs={"ret": {"w": w, "v": hex(v_other)}}))
        return o, r

    # -- named outputs
    def test_output_nan_payload_and_sign(self):
        for w, x, y in (("f64", 0x7FF8000000000000, 0xFFF8000000000000),
                        ("f64", 0x7FF8000000000000, 0x7FF0000000000001),   # quiet vs signalling payload
                        ("f32", 0x7FC00000, 0xFFC00000),
                        ("f32", 0x7FC00000, 0x7F800123),
                        ("f16", 0x7E00, 0xFE00),
                        ("bf16", 0x7FC0, 0xFFC1),
                        ("f80", 0x7FFFC000000000000000, 0xFFFFC000000000000001),
                        ("f80", 0x7FFFC000000000000000, 0x7FFF4000000000000000)):  # pseudo-NaN is a NaN
            with self.subTest(w=w, x=hex(x), y=hex(y)):
                self.modes(*self.out_sides(w, x, y), c_equal=True, ref_equal=False)

    def test_output_nan_vs_non_nan(self):
        for w, x, y in (("f64", 0x7FF8000000000000, 0x7FF0000000000000),   # NaN vs +Inf
                        ("f64", 0xFFF8000000000000, 0x0000000000000000),
                        ("f32", 0x7FC00000, 0x3F800000),
                        ("f16", 0x7E00, 0x7C00),
                        ("bf16", 0x7FC0, 0x7F80),
                        ("f80", 0x7FFFC000000000000000, 0x7FFF0000000000000000)):  # pseudo-Inf is no NaN
            with self.subTest(w=w, x=hex(x), y=hex(y)):
                self.modes(*self.out_sides(w, x, y), c_equal=False, ref_equal=False)
                self.modes(*self.out_sides(w, y, x), c_equal=False, ref_equal=False)

    def test_output_same_nan_bits_equal_in_both(self):
        self.modes(*self.out_sides("f32", 0xFFC00000, 0xFFC00000), c_equal=True, ref_equal=True)

    def test_output_signed_zero_is_not_nan_insensitive(self):
        self.modes(*self.out_sides("f64", 0, 1 << 63), c_equal=False, ref_equal=False)

    def test_untyped_output_is_bit_exact(self):
        # a bare hex value carries no fp-ness
        o = side("o", lambda a, b, s: dict(rots=[], kept=[], outputs={"ret": "0x7fc00000"}))
        r = side("x", lambda a, b, s: dict(rots=[], kept=[], outputs={"ret": "0xffc00000"}))
        self.modes(o, r, c_equal=False, ref_equal=False)

    def test_integer_typed_output_is_bit_exact(self):
        self.modes(*self.out_sides("i32", 0x7FC00000, 0xFFC00000), c_equal=False, ref_equal=False)

    # -- measured values (type from the record or from the rail's kept entry)
    def test_measured_nan(self):
        def mk(name, v, w_on_record):
            m = {"h": 3, "v": hex(v)}
            if w_on_record:
                m["w"] = "f32"
            return side(name, lambda a, b, s: dict(rots=[], kept=[keep(3, v, "f32", "measured")],
                                                   measured=[m]))
        for rec in (True, False):
            with self.subTest(w_on_record=rec):
                self.modes(mk("o", 0x7FC00000, rec), mk("x", 0xFFC00001, rec), c_equal=True, ref_equal=False)
                self.modes(mk("o", 0x7FC00000, rec), mk("x", 0x7F800000, rec), c_equal=False, ref_equal=False)

    # -- rotation list: register values and angles
    def csite(self, fn, site, kind, angle, reg=None):
        rec = {"ev": "site", "fn": fn, "site": site, "kind": kind,
               "angle": hex(angle) if isinstance(angle, int) else ang(angle)}
        if reg is not None:
            rec["reg"] = hex(reg)
        return rec

    def test_ry_on_fp_register_nan(self):
        # Ry(1.0) on an f32 rail holding NaN (a = 1) or 1.0f (a = 0)
        def val(a, nan):
            return nan if a else 0x3F800000
        ours = side("o", lambda a, b, s: dict(rots=[ry(1, 1.0)], kept=[keep(1, val(a, 0x7FC00000), "f32")]))
        c = side("c", lambda a, b, s: dict(rots=[self.csite("f", 1, "theta", 1.0, val(a, 0xFFC00001))], kept=[]))
        self.assertTrue(self.eq(ours, c, "c").equal, self.eq(ours, c, "c").reasons)
        c_inf = side("c", lambda a, b, s: dict(rots=[self.csite("f", 1, "theta", 1.0, val(a, 0x7F800000))],
                                               kept=[]))
        self.assertFalse(self.eq(ours, c_inf, "c").equal)
        ref = side("r", lambda a, b, s: dict(rots=[ry(1, 1.0)], kept=[keep(1, val(a, 0xFFC00001), "f32")]))
        self.assertFalse(self.eq(ours, ref, "ref").equal)
        same = side("r", lambda a, b, s: dict(rots=[ry(9, 1.0)], kept=[keep(9, val(a, 0x7FC00000), "f32")]))
        self.assertTrue(self.eq(ours, same, "ref").equal, self.eq(ours, same, "ref").reasons)

    def test_phase_nan_angle(self):
        # CR §2 (at 744da1b): ry/rz/phase with a non-finite angle is the identity, so a NaN-angle
        # phase is no gate in both modes, whatever the payload; a finite C phase is still a difference
        nan_a, nan_b = 0x7FF8000000000000, 0xFFF8000000000123
        ours = side("o", lambda a, b, s: dict(rots=[{"ev": "phase", "f": 7, "fv": a & b, "theta": hex(nan_a)}],
                                              kept=[]))
        c = side("c", lambda a, b, s: dict(rots=[self.csite("f", 3, "phi", nan_b)] if a & b else [], kept=[]))
        self.assertTrue(self.eq(ours, c, "c").equal, self.eq(ours, c, "c").reasons)
        c_num = side("c", lambda a, b, s: dict(rots=[self.csite("f", 3, "phi", 0.5)] if a & b else [], kept=[]))
        self.assertFalse(self.eq(ours, c_num, "c").equal)
        ref = side("r", lambda a, b, s: dict(rots=[{"ev": "phase", "f": 7, "fv": a & b, "theta": hex(nan_b)}],
                                             kept=[]))
        self.assertTrue(self.eq(ours, ref, "ref").equal)

    def test_ry_nan_angle_is_no_gate_in_both_modes(self):
        # CR §1.3: non-finite θ = identity, before any fp equality applies
        nan = 0xFFF8000000000000
        ours = side("o", lambda a, b, s: dict(rots=[{"ev": "ry", "h": 1, "theta": hex(nan), "ctl": [], "ctlv": []}],
                                              kept=[keep(1, a)]))
        ref = side("r", lambda a, b, s: dict(rots=[], kept=[keep(1, a)]))
        self.assertTrue(self.eq(ours, ref, "ref").equal, self.eq(ours, ref, "ref").reasons)
        c = side("c", lambda a, b, s: dict(rots=[self.csite("f", 1, "theta", 0x7FF8000000000001, a)], kept=[]))
        self.assertTrue(self.eq(ours, c, "c").equal, self.eq(ours, c, "c").reasons)


class RegisterVersions(unittest.TestCase):
    """cq-k19b: one register version per Ry (cq-lvkq) makes a rail rotated twice two _dep columns
    with the same values; they never formed a full grid, so every support fell back to every varying
    register and commuting gates were ordered."""

    def test_equal_columns_are_one(self):
        from cqcheck.compare import _dep
        a = (0, 1, 0, 1)
        b = (0, 0, 1, 1)
        regs = {(1, 0): a, (1, 1): a, (2, 0): b}
        self.assertEqual(_dep(b, regs), frozenset({(2, 0)}))
        self.assertEqual(_dep(a, regs), frozenset({(1, 0), (1, 1)}))
        self.assertEqual(_dep(tuple(x & y for x, y in zip(a, b)), regs), frozenset(regs))
        # not determined by the registers: every varying one, as before
        self.assertEqual(_dep((0, 1, 1, 0, 1), {(1, 0): (0, 1, 1, 0, 0), (2, 0): (0, 0, 0, 0, 0)}),
                         frozenset({(1, 0)}))

    def test_phase_commutes_with_a_twice_rotated_rail(self):
        def rots(order):
            return side("o", lambda a, b, s: dict(rots=order(b), kept=[keep(1, a, "i8"), keep(2, b, "i8"),
                                                                         keep(7, b)]))
        ref = rots(lambda b: [ry(2, 0.7), ry(1, 1.0), ry(1, 2.0), ph(7, b, 0.5)])
        ours = rots(lambda b: [ry(2, 0.7), ph(7, b, 0.5), ry(1, 1.0), ry(1, 2.0)])
        r = compare(ours, ref, QKEY, "ref")
        self.assertTrue(r.equal, r.reasons)
        # the phase on rail 1's value still does not commute with its Ry
        ref2 = side("o", lambda a, b, s: dict(rots=[ry(2, 0.7), ry(1, 1.0), ry(1, 2.0), ph(7, a, 0.5)],
                                              kept=[keep(1, a, "i8"), keep(2, b, "i8"), keep(7, a)]))
        ours2 = side("o", lambda a, b, s: dict(rots=[ry(2, 0.7), ph(7, a, 0.5), ry(1, 1.0), ry(1, 2.0)],
                                               kept=[keep(1, a, "i8"), keep(2, b, "i8"), keep(7, a)]))
        self.assertFalse(compare(ours2, ref2, QKEY, "ref").equal)


class COracleT1(unittest.TestCase):
    """oracle "c" reads cq-arch T1's side 'c' RunResult (bead cq-b0c): invert markers under CR rule
    17, outputs["ret"] only, measured records with h null, kept and clean None."""

    @staticmethod
    def site(fn, site, kind, angle=None, reg=None):
        return {"ev": "site", "fn": fn, "site": site, "kind": kind,
                "angle": None if angle is None else ang(angle), "reg": None if reg is None else hex(reg)}

    def beg(self, site=10):
        return self.site("f", site, "invert_begin")

    def end(self, site=11):
        return self.site("f", site, "invert_end")

    @staticmethod
    def c_run(s, rots, outputs=None, measured=(), violations=()):
        """A side 'c' RunResult exactly as T1 shapes it."""
        return RunResult(side="c", sample={"call": 0, "args": [s & 1, s >> 1]},
                         outputs=outputs if outputs is not None else {"ret": [], "end": "ret"},
                         measured=list(measured), rotations=list(rots), kept=None, clean=None,
                         violations=list(violations))

    def c_side(self, build):
        return [self.c_run(s, **build(s & 1, s >> 1, s)) for s in range(4)]

    def check(self, ours, c, equal, needle=None):
        r = compare(ours, c, QKEY, "c")
        self.assertEqual(r.equal, equal, r.reasons)
        if needle:
            self.assertTrue(any(needle in x for x in r.reasons), r.reasons)

    # -- (i) invert markers, CR rule 17
    def region_c(self):
        """Ry(1.0) on a, then inverted: Ry(2.0) on a, Ry(3.0) on a, P(0.5) on a&b."""
        return self.c_side(lambda a, b, s: dict(rots=[
            self.site("f", 0, "theta", 1.0, a), self.beg(),
            self.site("f", 1, "theta", 2.0, a), self.site("f", 2, "theta", 3.0, a)]
            + ([self.site("f", 3, "phi", 0.5)] if a & b else []) + [self.end()]))

    def lowered(self, rots):
        return side("o", lambda a, b, s: dict(rots=rots(a, b), kept=[keep(1, a)]))

    def test_invert_region_adjoint_equal(self):
        ours = self.lowered(lambda a, b: [ry(1, 1.0), ph(7, a & b, -0.5), ry(1, -3.0), ry(1, -2.0)])
        self.check(ours, self.region_c(), True)

    def test_invert_region_forward_angles_rejected(self):
        # what ignoring the markers would accept: the region emitted forward
        ours = self.lowered(lambda a, b: [ry(1, 1.0), ry(1, 2.0), ry(1, 3.0), ph(7, a & b, 0.5)])
        self.check(ours, self.region_c(), False, "no lowered gate")

    def test_invert_region_negated_not_reversed_rejected(self):
        ours = self.lowered(lambda a, b: [ry(1, 1.0), ry(1, -2.0), ry(1, -3.0), ph(7, a & b, -0.5)])
        self.check(ours, self.region_c(), False, "do not commute")

    def test_invert_region_reversed_not_negated_rejected(self):
        ours = self.lowered(lambda a, b: [ry(1, 1.0), ph(7, a & b, 0.5), ry(1, 3.0), ry(1, 2.0)])
        self.check(ours, self.region_c(), False)

    def test_gate_outside_region_not_negated(self):
        ours = self.lowered(lambda a, b: [ry(1, -1.0), ph(7, a & b, -0.5), ry(1, -3.0), ry(1, -2.0)])
        self.check(ours, self.region_c(), False, "C site f:0")

    def test_nested_regions_invert_twice(self):
        # begin [ Ry 2 ; begin [ Ry 3 ; Ry 4 ] end ] end -> emitted: Ry 3, Ry 4 (forward), then Ry -2
        c = self.c_side(lambda a, b, s: dict(rots=[
            self.beg(), self.site("f", 1, "theta", 2.0, a), self.beg(12),
            self.site("f", 2, "theta", 3.0, a), self.site("f", 3, "theta", 4.0, a), self.end(13), self.end()]))
        self.check(self.lowered(lambda a, b: [ry(1, 3.0), ry(1, 4.0), ry(1, -2.0)]), c, True)
        self.check(self.lowered(lambda a, b: [ry(1, -4.0), ry(1, -3.0), ry(1, -2.0)]), c, False)
        self.check(self.lowered(lambda a, b: [ry(1, -2.0), ry(1, 3.0), ry(1, 4.0)]), c, False)

    def test_measurement_in_region_flushes_forward(self):
        # cq-4593 (BACKEND_ABI 1.13): begin [ Ry 2 ; measure ; Ry 3 ; Ry 4 ] end -> Ry 2 forward (flushed by the
        # measurement), then Ry -4, Ry -3
        def rots(a):
            r = [self.beg(), self.site("f", 1, "theta", 2.0, a), self.site("f", 2, "theta", 3.0, a),
                 self.site("f", 3, "theta", 4.0, a), self.end()]
            for k, x in enumerate(r):
                x["nmeas"] = 0 if k < 2 else 1
            return r
        c = self.c_side(lambda a, b, s: dict(rots=rots(a), measured=[{"h": None, "w": "i1", "v": hex(a)}]))

        def ours(angles):
            return side("o", lambda a, b, s: dict(
                rots=[dict(ry(1, t), nmeas=0 if k == 0 else 1) for k, t in enumerate(angles)],
                kept=[keep(1, a)], measured=[{"h": 1, "w": "i1", "v": hex(a)}]))
        self.check(ours([2.0, -4.0, -3.0]), c, True)
        self.check(ours([-4.0, -3.0, -2.0]), c, False)

    def test_store_in_region_flushes_forward(self):
        # cq-066r (CR rule 17, BACKEND_ABI 1.13): begin [ Ry 2 ; store ; Ry 3 ] end -> Ry 2 forward, then Ry -3
        def rots(a):
            r = [self.beg(), self.site("f", 1, "theta", 2.0, a), self.site("f", 2, "theta", 3.0, a), self.end()]
            for k, x in enumerate(r):
                x["nflush"] = 0 if k < 2 else 1
            return r
        c = self.c_side(lambda a, b, s: dict(rots=rots(a)))
        self.check(self.lowered(lambda a, b: [ry(1, 2.0), ry(1, -3.0)]), c, True)
        self.check(self.lowered(lambda a, b: [ry(1, -3.0), ry(1, -2.0)]), c, False)

    def test_region_emission(self):
        from cqcheck.compare import region_emission
        e = [("invert_begin", 0), ("theta", 0), ("invert_begin", 0), ("phi", 0), ("theta", 1), ("invert_end", 1),
             ("invert_end", 1)]
        self.assertEqual(region_emission(e, 1)[0], [(1, False), (3, False), (4, False)])
        self.assertEqual(region_emission([("invert_begin", 0), ("theta", 0), ("phi", 0), ("invert_end", 0)])[0],
                         [(2, True), (1, True)])
        self.assertEqual(region_emission([("invert_begin", 0), ("theta", 0)], 0, open_end=True)[0:3:2],
                         ([(1, True)], 1))

    def test_repeated_site_inside_and_outside_region(self):
        # 61: the same call site reached forward, then inside the region (occurrence 1, negated)
        c = self.c_side(lambda a, b, s: dict(rots=[
            self.site("p", 0, "theta", 1.0, a), self.beg(), self.site("p", 0, "theta", 1.0, a), self.end()]))
        self.check(self.lowered(lambda a, b: [ry(1, 1.0), ry(1, -1.0)]), c, True)
        self.check(self.lowered(lambda a, b: [ry(1, 1.0), ry(1, 1.0)]), c, False)

    def test_unbalanced_markers_read_by_rule_17(self):
        # CR rule 17 (2026-11-02, cq-asfn): an end with no open region closes nothing (its begin was in the other
        # arm); a begin left open holds the rest of the sample (its end was in the other arm).
        def c_of(rots):
            return self.c_side(lambda a, b, s, rots=rots: dict(
                rots=[dict(r, reg=hex(a)) if r["kind"] == "theta" else r for r in rots]))
        open_begin = c_of([self.beg(), self.site("f", 1, "theta", 2.0, 0)])
        self.check(self.lowered(lambda a, b: [ry(1, -2.0)]), open_begin, True)
        self.check(self.lowered(lambda a, b: [ry(1, 2.0)]), open_begin, False, "C site")
        lone_end = c_of([self.site("f", 1, "theta", 2.0, 0), self.end()])
        self.check(self.lowered(lambda a, b: [ry(1, 2.0)]), lone_end, True)
        self.check(self.lowered(lambda a, b: [ry(1, -2.0)]), lone_end, False, "C site")

    # -- (ii) outputs["ret"] and the host output only (T1 as amended by cq-e4jk)
    @staticmethod
    def ret(v):
        return [{"call": 0, "fn": "f", "v": {"w": "i32", "v": hex(v)}}]

    def test_ret_only_compared(self):
        ours = side("o", lambda a, b, s: dict(rots=[], kept=[],
                                              outputs={"ret": self.ret(a + b), "stdout": "hi\n", "exit": 0}))
        c = self.c_side(lambda a, b, s: dict(rots=[], outputs={"ret": self.ret(a + b), "end": "ret",
                                                                 "stdout": "hi\n"}))
        self.check(ours, c, True)
        c_out = self.c_side(lambda a, b, s: dict(rots=[], outputs={"ret": self.ret(a + b), "end": "ret"}))
        self.check(ours, c_out, False, "host stdout differs")
        c_bad = self.c_side(lambda a, b, s: dict(rots=[], outputs={"ret": self.ret(a | b), "end": "ret"}))
        self.check(ours, c_bad, False, "returns")

    def test_ret_still_compared_against_ref(self):
        o = side("o", lambda a, b, s: dict(rots=[], kept=[], outputs={"ret": self.ret(a), "stdout": "", "exit": 0}))
        r = side("r", lambda a, b, s: dict(rots=[], kept=[], outputs={"ret": self.ret(a), "stdout": "", "exit": 1}))
        self.assertFalse(compare(o, r, QKEY, "ref").equal)

    # -- (iii) measured records with h null, kept/clean None
    def test_measured_h_null_and_kept_clean_none(self):
        ours = side("o", lambda a, b, s: dict(rots=[ry(1, 1.0)], kept=[keep(1, a, "i1", "measured")],
                                              measured=[{"h": 1, "v": hex(a)}]))
        c = self.c_side(lambda a, b, s: dict(rots=[self.site("f", 0, "theta", 1.0, a)],
                                             measured=[{"h": None, "w": "i1", "v": hex(a)}]))
        self.check(ours, c, True)
        c_bad = self.c_side(lambda a, b, s: dict(rots=[self.site("f", 0, "theta", 1.0, a)],
                                                 measured=[{"h": None, "w": "i1", "v": hex(b)}]))
        self.check(ours, c_bad, False, "measurement 0")
        c_w = self.c_side(lambda a, b, s: dict(rots=[self.site("f", 0, "theta", 1.0, a)],
                                               measured=[{"h": None, "w": "i8", "v": hex(a)}]))
        ours_w = side("o", lambda a, b, s: dict(rots=[ry(1, 1.0)], kept=[keep(1, a, "i1", "measured")],
                                                measured=[{"h": 1, "w": "i1", "v": hex(a)}]))
        self.check(ours_w, c_w, False, "of i1 != i8")


class AKRule(unittest.TestCase):
    """CR §6 a_K rule (ruling 2026-10-27, cq-1di; bead cq-9rt), against "c". A K-loop f:%7 with
    K = 4: before it Ry(1.0) on register x (h=1, x = s); each trip j a phase P(0.5) on trip j's
    predicate (C site f:1); after it Ry(2.0) on x (C site f:2). C trip counts T[s]; a sample with
    T[s] > 4 is capped, its C program stopped after trip 4 (cut = 1 + 4 rotations). Ours runs 4
    trips and keeps a_K on h=9."""

    K = 4
    LOOP = "f:%7"

    @staticmethod
    def site(fn, site, kind, angle, reg=None):
        return {"ev": "site", "fn": fn, "site": site, "kind": kind, "angle": ang(angle),
                "reg": None if reg is None else hex(reg)}

    @staticmethod
    def ret(v):
        return [{"call": 0, "fn": "f", "v": {"w": "i32", "v": hex(v)}}]

    def c_side(self, T, past_cut=False, measure=False):
        out = []
        for s in range(4):
            capped = T[s] > self.K
            trips = min(T[s], self.K) if capped and not past_cut else T[s]
            rots = [self.site("f", 0, "theta", 1.0, s)] + [self.site("f", 1, "phi", 0.5)] * trips
            meas = []
            if not capped or past_cut:
                rots.append(self.site("f", 2, "theta", 2.0, s))
                if measure:
                    meas = [{"h": None, "w": "i8", "v": hex(s)}]
            rec = {"loop": self.LOOP, "act": 0, "n": min(T[s], self.K), "capped": capped}
            if capped:
                rec.update(cut=1 + self.K, mcut=0)
            outputs = {"loops": [rec], "end": "cap:" + self.LOOP if capped else "ret"}
            outputs["ret"] = self.ret(min(T[s], self.K)) if not capped or past_cut else []
            out.append(RunResult(side="c", sample={"call": 0, "args": [s & 1, s >> 1]}, outputs=outputs,
                                 measured=meas, rotations=rots, kept=None, clean=None, violations=[]))
        return out

    def ours(self, T, ak=None, fire=None, extra=None, ret=None, measure=False, with_ak=True, ak_role="a_K"):
        """ak[s]: a_K's value (default T[s] > K); fire(j, s): trip j's phase fires (default j <= T[s]);
        with_ak False: no a_K rail is kept (a loop no sample caps, cq-tt2j); ak_role: the exit role the runtime gives
        it (a_K when run.kept_ak_module identifies it structurally, cq-1leyz)."""
        out = []
        for s in range(4):
            a_k = (T[s] > self.K) if ak is None else ak[s]
            rots = [ry(1, 1.0)] + (extra(s) if extra else [])
            for j in range(1, self.K + 1):
                on = (j <= T[s]) if fire is None else fire(j, s)
                rots.append(ph(20 + j, on, 0.5))
            rots.append(ry(1, 2.0))
            kept = [keep(1, s, "i8"), keep(9, int(a_k), "i1", ak_role)][:2 if with_ak else 1]
            meas = []
            if measure:
                kept[0] = keep(1, s, "i8", "measured")
                meas = [{"h": 1, "w": "i8", "v": hex(s)}]
            r = min(T[s], self.K) if ret is None else ret(s)
            out.append(run("o", s, rots, kept, outputs={"ret": self.ret(r), "stdout": "", "exit": 0},
                           measured=meas))
        return out

    def check(self, ours, c, equal, needle=None):
        r = compare(ours, c, QKEY, "c")
        self.assertEqual(r.equal, equal, r.reasons)
        if needle:
            self.assertTrue(any(needle in x for x in r.reasons), r.reasons)

    def test_cut_inside_invert_region(self):
        # cq-088c: the K-loop inside a cq_invert region (begin before f:1's trips, end after them);
        # a capped sample's cut lies inside the region, which then closes at the cut. Before:
        # CompareError "the cut ... lies inside a cq_invert region"
        beg = {"ev": "site", "fn": "f", "site": 10, "kind": "invert_begin", "angle": None, "reg": None}
        end = {"ev": "site", "fn": "f", "site": 11, "kind": "invert_end", "angle": None, "reg": None}
        T = self.CAP
        c = []
        for r in self.c_side(T):
            rots = list(r.rotations)
            capped = T[r.sample["args"][0] | r.sample["args"][1] << 1] > self.K
            rots.insert(1, beg)
            if not capped:
                rots.insert(len(rots) - 1, end)
            outputs = dict(r.outputs, loops=[dict(l, cut=l["cut"] + 1) if l["capped"] else l
                                             for l in r.outputs["loops"]])
            c.append(dataclasses.replace(r, rotations=rots, outputs=outputs))

        def ours(angle):
            out = []
            for s in range(4):
                rots = [ry(1, 1.0)] + [ph(20 + j, j <= T[s], angle) for j in range(self.K, 0, -1)] + [ry(1, 2.0)]
                out.append(run("o", s, rots, [keep(1, s, "i8"), keep(9, int(T[s] > self.K), "i1", "a_K")],
                               outputs={"ret": self.ret(min(T[s], self.K)), "stdout": "", "exit": 0}))
            return out
        self.check(ours(-0.5), c, True)
        self.check(ours(0.5), c, False)

    CAP = (0, 2, 9, 7)        # samples 2 and 3 capped
    LEQ = (0, 2, 3, 4)        # none capped; sample 3 exits after exactly K trips

    def test_capped_ak_one_passes(self):
        self.check(self.ours(self.CAP), self.c_side(self.CAP), True)

    def test_capped_ak_zero_fails(self):
        self.check(self.ours(self.CAP, ak=(0, 0, 0, 0)), self.c_side(self.CAP), False, "a_K of loop f:%7")
        self.check(self.ours(self.CAP, ak=(0, 0, 1, 0)), self.c_side(self.CAP), False, "a_K of loop f:%7")

    def test_ak_one_on_sample_with_at_most_K_trips_fails(self):
        self.check(self.ours(self.CAP, ak=(0, 1, 1, 1)), self.c_side(self.CAP), False, "a_K of loop f:%7")

    def test_ak_not_a_measured_rail(self):
        ours = self.ours(self.CAP)
        for rr in ours:
            rr.kept[1]["role"] = "measured"
        self.check(ours, self.c_side(self.CAP), False, "a_K of loop f:%7")

    def test_uncapped_compared_fully(self):
        self.check(self.ours(self.LEQ, with_ak=False), self.c_side(self.LEQ), True)
        # an i1 rail live where no sample is cut that is not the structural a_K (cq-1leyz) is a leak (cq-tt2j)
        self.check(self.ours(self.LEQ, ak_role="garbage"), self.c_side(self.LEQ), False, "a leak; cq-tt2j")
        # every clause still decides: the return, a trip's rotation, the post-loop rotation
        self.check(self.ours(self.LEQ, ret=lambda s: 7, with_ak=False), self.c_side(self.LEQ), False, "returns")
        self.check(self.ours(self.LEQ, fire=lambda j, s: j <= min(self.LEQ[s], 2), with_ak=False),
                   self.c_side(self.LEQ), False, "f:1")
        c = self.c_side(self.LEQ)
        c[1] = dataclasses.replace(c[1], rotations=c[1].rotations[:-1])
        self.check(self.ours(self.LEQ, with_ak=False), c, False)

    def test_capped_ret_not_compared(self):
        # the C program stopped at the cap: its "ret" is absent (or anything); ours stands
        self.check(self.ours(self.CAP, ret=lambda s: 99 if s >= 2 else min(self.CAP[s], 4)),
                   self.c_side(self.CAP), True)
        self.check(self.ours(self.CAP, ret=lambda s: 99), self.c_side(self.CAP), False, "returns")

    def test_rotation_list_truncated_at_trip_K(self):
        # the C side recorded trips 5.. and the code after the loop past the cut: compared through trip K
        self.check(self.ours(self.CAP), self.c_side(self.CAP, past_cut=True), True)

    def test_trips_through_K_still_compared_on_capped_sample(self):
        # sample 2 is capped, yet its trip 3 is before the cut: ours must fire it
        fire = lambda j, s: (j <= self.CAP[s]) and not (s == 2 and j == 3)  # noqa: E731
        self.check(self.ours(self.CAP, fire=fire), self.c_side(self.CAP), False, "f:1")

    def test_extra_gate_before_the_cut_on_capped_sample(self):
        # a gate firing only on capped sample 2, before a gate of trip 1 on the same register
        extra = lambda s: [ry(1, 3.0, ctl=[30], ctlv=[int(s == 2)])]  # noqa: E731
        self.check(self.ours(self.CAP, extra=extra), self.c_side(self.CAP), False, "before the cut")

    def test_measured_prefix_on_capped_sample(self):
        self.check(self.ours(self.CAP, measure=True), self.c_side(self.CAP, measure=True), True)
        c = self.c_side(self.CAP, measure=True)
        c[0] = dataclasses.replace(c[0], measured=[{"h": None, "w": "i8", "v": "0x5"}])
        self.check(self.ours(self.CAP, measure=True), c, False, "measurement 0")

    def test_malformed_loop_record_is_an_internal_error(self):
        from cqcheck.compare import CompareError
        c = self.c_side(self.CAP)
        bad = dict(c[2].outputs, loops=[{"loop": self.LOOP, "act": 0, "n": 4, "capped": True}])
        c[2] = dataclasses.replace(c[2], outputs=bad)
        with self.assertRaises(CompareError):
            compare(self.ours(self.CAP), c, QKEY, "c")


class AbortRule(unittest.TestCase):
    """CR rule 16 / §1.3 abort rule against "c" (bead cq-ouml), shaped like 45: register x (h=1, i8,
    x = s); Ry(1.0) on x (C site f:0); on x == 3 abort(), else Ry(2.0) on x (C site f:1) and return
    x. Ours keeps abort_i1's flag (h=9, role abort, x == 3) and runs on: Ry(2.0) fires on every
    sample, x is measured and returned on every sample."""

    END = 3

    @staticmethod
    def site(site, angle, reg):
        return {"ev": "site", "fn": "f", "site": site, "kind": "theta", "angle": ang(angle), "reg": hex(reg)}

    def c(self, end="noreturn:abort"):
        out = []
        for s in range(4):
            rots = [self.site(0, 1.0, s)]
            if s == self.END:
                outputs = {"ret": [], "end": end, "loops": []}
                meas = []
            else:
                rots.append(self.site(1, 2.0, s))
                outputs = {"ret": [{"call": 0, "fn": "f", "v": {"w": "i8", "v": hex(s)}}], "end": "ret", "loops": []}
                meas = [{"h": None, "w": "i8", "v": hex(s)}]
            out.append(RunResult(side="c", sample={"call": 0, "args": [s & 1, s >> 1]}, outputs=outputs,
                                 measured=meas, rotations=rots, kept=None, clean=None, violations=[]))
        return out

    def ours(self, flag=lambda s: int(s == 3), role="abort", first=lambda s: 1, ret=lambda s: s, drop=False):
        out = []
        for s in range(4):
            rots = [ry(1, 1.0, [8], [first(s)]), ry(1, 2.0)]
            kept = [keep(1, s, "i8", "measured")]
            if not drop:
                kept.append(keep(9, flag(s), "i1", role))
            out.append(run("o", s, rots, kept, measured=[{"h": 1, "w": "i8", "v": hex(s)}],
                           outputs={"ret": [{"call": 0, "fn": "f", "v": {"w": "i8", "v": hex(ret(s))}}]}))
        return out

    def check(self, ours, c, equal, needle=None):
        r = compare(ours, c, QKEY, "c")
        self.assertEqual(r.equal, equal, r.reasons)
        if needle:
            self.assertTrue(any(needle in x for x in r.reasons), r.reasons)

    def test_abort_flag_one_passes(self):
        # fails before cq-ouml: "returns [...] != []" and "1 measurements != 0" on sample 3
        self.check(self.ours(), self.c(), True)
        self.check(self.ours(), self.c("raise:6"), True)
        self.check(self.ours(), self.c("noreturn:llvm.trap"), True)

    def test_dropped_abort_flag_rejected(self):
        self.check(self.ours(drop=True), self.c(), False, "no kept abort flag")

    def test_host_exit_under_quantum_condition_leaks_i1(self):
        # pred_host_end REAL: ours makes C's exit(1) itself under the quantum condition x == 3, the condition's i1 rail
        # live. Ours ended where C did, so no activation past the C end can account for a garbage i1: a leak.
        def mine(cond):
            out = self.ours(drop=True)
            o = out[self.END]
            out[self.END] = dataclasses.replace(o, rotations=o.rotations[:1], measured=[], outputs={"host_end": 1},
                                                kept=[keep(1, self.END, "i8")] + ([keep(10, 1, "i1", "garbage")] if cond else []))
            return out
        c = self.c("noreturn:exit")
        c[self.END] = dataclasses.replace(c[self.END], outputs=dict(c[self.END].outputs, exit_status=1))
        self.check(mine(False), c, True)
        self.check(mine(True), c, False, "a leak")

    def test_zero_abort_flag_rejected(self):
        self.check(self.ours(flag=lambda s: 0), self.c(), False, "no kept abort flag")

    def test_abort_flag_needs_abort_role(self):
        for role in ("frozen", "measured", "tape"):
            self.check(self.ours(role=role), self.c(), False, "no kept abort flag")
        # a garbage i1 flag live on a returning sample is a leak first (cq-tt2j)
        self.check(self.ours(role="garbage"), self.c(), False, "a leak; cq-tt2j")

    def test_abort_flag_one_on_returning_sample_rejected(self):
        self.check(self.ours(flag=lambda s: int(s >= 2)), self.c(), False, "returns and our abort flag")

    def test_before_the_end_still_compared(self):
        # the gate of site f:0 must fire on the ended sample too: it precedes the abort
        self.check(self.ours(first=lambda s: int(s != 3)), self.c(), False, "f:0")

    def test_ret_compared_on_returning_samples(self):
        self.check(self.ours(ret=lambda s: 7 if s == 3 else s), self.c(), True)
        self.check(self.ours(ret=lambda s: 7), self.c(), False, "returns")

    def test_extra_c_measurement_before_the_end_still_compared(self):
        c = self.c()
        c[3] = dataclasses.replace(c[3], measured=[{"h": None, "w": "i8", "v": "0x5"}])
        self.check(self.ours(), c, False, "measurement 0")

    def test_ordinary_end_is_not_an_abort(self):
        self.check(self.ours(), self.c("ret"), False, "returns")

    # -- cq-088c: a sample that ends inside a cq_invert region
    def region_c(self):
        """f:0 Ry(1.0); invert_begin; f:1 Ry(2.0); on x == 3 abort() (the region never closes), else
        f:2 Ry(3.0); invert_end."""
        out = []
        for s in range(4):
            rots = [self.site(0, 1.0, s), {"ev": "site", "fn": "f", "site": 10, "kind": "invert_begin",
                                           "angle": None, "reg": None},
                    self.site(1, 2.0, s)]
            if s != self.END:
                rots += [self.site(2, 3.0, s), {"ev": "site", "fn": "f", "site": 11, "kind": "invert_end",
                                                "angle": None, "reg": None}]
            out.append(RunResult(side="c", sample={"call": 0, "args": [s & 1, s >> 1]},
                                 outputs={"end": "noreturn:abort" if s == self.END else "ret", "loops": []},
                                 measured=[], rotations=rots, kept=None, clean=None, violations=[]))
        return out

    def region_ours(self, rots):
        return [run("o", s, rots(s), [keep(1, s, "i8"), keep(9, int(s == self.END), "i1", "abort")])
                for s in range(4)]

    def test_end_inside_invert_region(self):
        # fails before cq-088c: "1 C invert_begin(s) without a matching invert_end" on sample 3. Rule 17
        # emits the region reversed: the reached f:1 is the region's last gate, f:2 (unknown past the
        # end) comes before it
        c = self.region_c()
        self.check(self.region_ours(lambda s: [ry(1, 1.0), ry(1, -3.0), ry(1, -2.0)]), c, True)
        # the region forward, or not negated, is still a difference
        self.check(self.region_ours(lambda s: [ry(1, 1.0), ry(1, 2.0), ry(1, 3.0)]), c, False)
        self.check(self.region_ours(lambda s: [ry(1, 1.0), ry(1, 3.0), ry(1, 2.0)]), c, False)
        # the reached f:1 must fire on the ended sample too
        self.check(self.region_ours(lambda s: [ry(1, 1.0), ry(1, -3.0), ry(1, -2.0, [8], [int(s != 3)])]),
                   c, False, "f:1")

    def test_unclosed_region_on_a_returning_sample_still_a_difference(self):
        c = self.region_c()
        c[0] = dataclasses.replace(c[0], rotations=c[0].rotations[:3])
        # CR rule 17 (2026-11-02): the open region holds the rest of the sample, read reversed; ours is not that.
        self.check(self.region_ours(lambda s: [ry(1, 1.0), ry(1, -3.0), ry(1, -2.0)]), c, False, "C site")


class Rule2Measure(unittest.TestCase):
    """CR rule 2 against "c" (bead cq-tnrb), shaped like 155: registers x (h=1, x = a) and y (h=2,
    y = b), i8. C: if (x > 0) measure y; then measure x. Ours measures y unconditionally, then x."""

    def c(self, build=None):
        """C sites f:1 (y) and f:2 (x); where a = 0 the quantum branch on x skips f:1 before any C measurement (rulings
        Q3 part 2, 306c16039: outputs["skips"], each measurement's site "cs")."""
        def meas(a, b):
            return ([{"h": None, "w": "i8", "v": hex(b), "cs": "f:1"}] if a else []) + \
                [{"h": None, "w": "i8", "v": hex(a), "cs": "f:2"}]
        skips = (lambda a: [] if a else [{"n": 0, "q": True, "s": ["f:1"], "e": 0}]) if build is None else (lambda a: [])
        build = build or meas
        return [RunResult(side="c", sample={"call": 0, "args": [s & 1, s >> 1]},
                          outputs={"ret": [], "end": "ret", "loops": [], "skips": skips(s & 1), "entered": ["f"]},
                          measured=build(s & 1, s >> 1), rotations=[], kept=None, clean=None, violations=[])
                for s in range(4)]

    def ours(self, meas=None):
        """meas(a, b) -> [(h, value)] in order; default [(2, b), (1, a)]. Rail h is measured at our site f:6+h."""
        meas = meas or (lambda a, b: [(2, b), (1, a)])
        out = []
        for s in range(4):
            a, b = s & 1, s >> 1
            ms = meas(a, b)
            kept = [keep(h, v, "i8", "measured") for h, v in ms]
            out.append(run("o", s, [], kept, outputs={"entered": ["f"]},
                           measured=[{"h": h, "w": "i8", "v": hex(v), "fn": "f", "site": 6 + h} for h, v in ms]))
        return out

    def check(self, ours, c, equal, needle=None):
        r = compare(ours, c, QKEY, "c")
        self.assertEqual(r.equal, equal, r.reasons)
        if needle:
            self.assertTrue(any(needle in x for x in r.reasons), r.reasons)

    def test_hoisted_arm_measurement_accepted(self):
        # fails before cq-tnrb: "2 measurements != 1" on the samples with a = 0
        self.check(self.ours(), self.c(), True)

    def test_unconditional_measurement_outside_any_arm_rejected(self):
        # a register the C program measures on no path: z (h=3) reads 7
        self.check(self.ours(lambda a, b: [(3, 7), (2, b), (1, a)]), self.c(), False, "match no C measurement here")
        # y measured although the C program never measures it
        self.check(self.ours(), self.c(lambda a, b: [{"h": None, "w": "i8", "v": hex(a)}]), False,
                   "match no C measurement here")

    def test_c_measurement_still_needed(self):
        self.check(self.ours(lambda a, b: [(1, a)]), self.c(), False, "measurements")

    def test_value_still_compared(self):
        self.check(self.ours(lambda a, b: [(2, 1 - b), (1, a)]), self.c(), False)
        self.check(self.ours(lambda a, b: [(2, b), (1, 1 - a)]), self.c(), False)

    def test_order_still_compared(self):
        self.check(self.ours(lambda a, b: [(1, a + 4), (2, b)]),
                   self.c(lambda a, b: [{"h": None, "w": "i8", "v": hex(v)} for v in ([b] if a else []) + [a + 4]]),
                   False)

    def test_type_still_compared(self):
        c = self.c(lambda a, b: ([{"h": None, "w": "i16", "v": hex(b)}] if a else [])
                   + [{"h": None, "w": "i8", "v": hex(a)}])
        self.check(self.ours(), c, False)


class RolledSiteRegister(unittest.TestCase):
    """cq-2pdir (rulings Q3, Q8, Q9; cq-47f8h: the rolled body gives one site, K executions): me_cbr's h shape. Register w
    (h=1, w = b, i8). C: while (a) { measure w; a = 0 } -- trip 0 reached iff a, its exit quantum (skip of site h:1). Ours
    (rolled): the one site 7 runs on trip 0 whatever a; run.py names the register each execution read through a classical
    choice ("reg"). Where a = 0 the execution is an extra (Q3: accepted when the C run left the site by a quantum exit) and
    must measure the site's register, the one it measures where C reaches it."""

    def c(self):
        out = []
        for s in range(4):
            a, b = s & 1, s >> 1
            meas = [{"h": None, "w": "i8", "v": hex(b), "cs": "h:1"}] if a else []
            skips = [] if a else [{"n": 0, "q": True, "s": ["h:1"], "e": None}]
            out.append(RunResult(side="c", sample={"call": 0, "args": [a, b]},
                                 outputs={"ret": [], "end": "ret", "loops": [], "skips": skips, "entered": ["h"]},
                                 measured=meas, rotations=[], kept=None, clean=None, violations=[]))
        return out

    def ours(self, extra_reg, extra_v=lambda b: b, reg_on_reached="L 0"):
        out = []
        for s in range(4):
            a, b = s & 1, s >> 1
            m = {"h": 2, "w": "i8", "v": hex(b if a else extra_v(b)), "fn": "h", "site": 7}
            r = reg_on_reached if a else extra_reg
            if r is not None:
                m["reg"] = r
            out.append(run("o", s, [], [keep(2, int(m["v"], 16), "i8", "measured")], outputs={"entered": ["h"]},
                           measured=[m]))
        return out

    def check(self, ours, equal):
        r = compare(ours, self.c(), QKEY, "c")
        self.assertEqual(r.equal, equal, r.reasons)
        if not equal:
            self.assertTrue(any("match no C measurement here" in x for x in r.reasons), r.reasons)

    def test_extra_reads_the_sites_register(self):
        self.check(self.ours("L 0"), True)
        self.check(self.ours(None, reg_on_reached=None), True)    # no classical choice: Q3 as before

    def test_extra_reads_another_register_rejected(self):
        # the mutant: on the trip C does not reach the site measures v's carried register (reading 3), not w; before
        # cq-2pdir accepted, its value being no event (Q9)
        self.check(self.ours("L 1", lambda b: 3), False)


class ReRead(unittest.TestCase):
    """CR rule 2, ABI 1.3 (cq-q4a9e): a cqrt_measure of a rail already measured is a classical re-read, no measurement of
    ours (the evaluator logs it as "reread", run.py keeps it in outputs["rereads"] with the count of our measurements
    before it). The C program may measure twice where the circuit holds both values in one rail (p6: x and old one value
    on the zero-trip path): the re-read stands for the second C measurement. Register x (h=1, x = a), y (h=2, y = b), i8."""

    def c(self, vals):
        return [RunResult(side="c", sample={"call": 0, "args": [s & 1, s >> 1]},
                          outputs={"ret": [], "end": "ret", "loops": []},
                          measured=[{"h": None, "w": "i8", "v": hex(v)} for v in vals(s & 1, s >> 1)],
                          rotations=[], kept=None, clean=None, violations=[]) for s in range(4)]

    def ours(self, meas, rereads=lambda a, b: []):
        """meas(a, b) -> [(h, value)]; rereads(a, b) -> [(h, value, measurements before it)]."""
        out = []
        for s in range(4):
            a, b = s & 1, s >> 1
            ms = meas(a, b)
            rr = [{"h": h, "w": "i8", "v": hex(v), "at": at} for h, v, at in rereads(a, b)]
            out.append(run("o", s, [], [keep(h, v, "i8", "measured") for h, v in ms],
                           outputs={"rereads": rr} if rr else None,
                           measured=[{"h": h, "w": "i8", "v": hex(v)} for h, v in ms]))
        return out

    def check(self, ours, c, equal):
        r = compare(ours, c, QKEY, "c")
        self.assertEqual(r.equal, equal, r.reasons)

    def test_reread_stands_for_c_measurement(self):
        # fails before cq-q4a9e: "1 measurements != 2"
        self.check(self.ours(lambda a, b: [(1, a)], lambda a, b: [(1, a, 1)]), self.c(lambda a, b: [a, a]), True)
        # between two measurements of ours
        self.check(self.ours(lambda a, b: [(1, a), (2, b + 2)], lambda a, b: [(1, a, 1)]),
                   self.c(lambda a, b: [a, a, b + 2]), True)

    def test_reread_no_c_counterpart_is_no_event(self):
        self.check(self.ours(lambda a, b: [(1, a)], lambda a, b: [(1, a, 1)]), self.c(lambda a, b: [a]), True)

    def test_dropped_first_measurement_rejected(self):
        # mutant: the first measurement dropped, so the second is the rail's first: one measurement, no re-read
        self.check(self.ours(lambda a, b: [(1, a)]), self.c(lambda a, b: [a, a]), False)

    def test_other_rail_rejected(self):
        # mutant: the second site measures another rail (y), not a re-read of x
        self.check(self.ours(lambda a, b: [(1, a), (2, b)]), self.c(lambda a, b: [a, a]), False)
        # a re-read of a rail ours never measured stands for nothing
        self.check(self.ours(lambda a, b: [(1, a)], lambda a, b: [(2, a, 1)]), self.c(lambda a, b: [a, a]), False)

    def test_reread_value_differs_rejected(self):
        # mutant: the rail changed after its measurement, the re-read reads another value (which C also reads)
        self.check(self.ours(lambda a, b: [(1, a)], lambda a, b: [(1, 1 - a, 1)]), self.c(lambda a, b: [a, 1 - a]), False)
        self.check(self.ours(lambda a, b: [(1, a)], lambda a, b: [(1, 1 - a, 1)]), self.c(lambda a, b: [a, a]), False)


class UnPrep(unittest.TestCase):
    """CR rule 10 un-prep against "c" (bead cq-9gi3), shaped like 133's prep_twice: a register r
    (h=3, i32, seed R0) prepared Ry(T1) under a (C site f:0), then overwritten: undone by Ry(-T1)
    under a & b (the conjunction flag, no C reach of its own), reset, and prepared Ry(T2) under b
    (C site f:1)."""

    T1, T2, R0 = -3.7, 0.6, 8

    @staticmethod
    def site(fn, site, angle, reg):
        return {"ev": "site", "fn": fn, "site": site, "kind": "theta", "angle": ang(angle), "reg": hex(reg)}

    @staticmethod
    def ryv(h, theta, flag, on, v):
        return dict(ry(h, theta, [flag], [on]), w="i32", v=hex(v))

    def c(self, first=True, second=True):
        def build(s):
            a, b = s & 1, s >> 1
            rots = ([self.site("f", 0, self.T1, 0)] if first and a else []) + \
                   ([self.site("f", 1, self.T2, 0)] if second and b else [])
            return RunResult(side="c", sample={"call": 0, "args": [a, b]}, outputs={"ret": [], "end": "ret"},
                             measured=[], rotations=rots, kept=None, clean=None, violations=[])
        return [build(s) for s in range(4)]

    def ours(self, unprep=None, first=True, second=True):
        """unprep(a, b, r) -> list of extra records at the un-prep's position (r: the value there)."""
        if unprep is None:
            unprep = lambda a, b, r: [self.ryv(3, -self.T1, 6, a & b, r)]  # noqa: E731
        R0 = self.R0

        def build(a, b, s):
            r = 0 if a and first else R0
            rots = [self.ryv(3, self.T1, 5, a, r)] if first else []
            rots += unprep(a, b, r)
            if a and b:
                r = R0
            if b:
                r = 0
            if second:
                rots.append(self.ryv(3, self.T2, 7, b, r))
            return dict(rots=rots, kept=[keep(3, r, "i32"), keep(4, 0, "i32")])
        return side("o", build)

    # cq-ia96, cq-yzuc: f:0 and f:1 are one register, f:1 seeding it afresh (r = 0 before it)
    REGS = {"f:0": (("@f", 0), frozenset()), "f:1": (("@f", 0), frozenset())}

    def check(self, ours, c, equal, needle=None, registers=REGS):
        reasons = _compare(ours, c, "c", classical_key=QKEY, registers=registers)
        self.assertEqual(not reasons, equal, reasons)
        if needle:
            self.assertTrue(any(needle in x for x in reasons), reasons)

    def test_unprep_accepted(self):
        # fails before cq-9gi3: "corresponds to no C site"
        self.check(self.ours(), self.c(), True)

    def test_unprep_without_registers_rejected(self):
        # cq-yzuc: without the C program's register webs no overwrite is known
        self.check(self.ours(), self.c(), False, "no C site", registers=None)

    def test_unprep_before_in_place_rotation_rejected(self):
        # cq-yzuc: f:1 rotates f:0's value in place (CQ.h): a second Ry on r, no overwrite
        regs = {"f:0": (("@f", 0), frozenset()), "f:1": (("@f", 0), frozenset({"f:0"}))}
        self.check(self.ours(), self.c(), False, "no C site", registers=regs)

    def test_unprep_before_other_register_rejected(self):
        # cq-yzuc: f:1 prepares another register
        regs = {"f:0": (("@f", 0), frozenset()), "f:1": (("@f", 9), frozenset())}
        self.check(self.ours(), self.c(), False, "no C site", registers=regs)

    def test_unprep_wrong_angle_rejected(self):
        for th in (self.T1, -self.T1 + 0.25, -self.T2):
            self.check(self.ours(lambda a, b, r, th=th: [self.ryv(3, th, 6, a & b, r)]), self.c(), False,
                       "no C site")

    def test_unprep_wrong_target_rejected(self):
        self.check(self.ours(lambda a, b, r: [self.ryv(4, -self.T1, 6, a & b, 0)]), self.c(), False)

    def test_unprep_without_earlier_prep_rejected(self):
        self.check(self.ours(first=False), self.c(first=False), False, "no C site")

    def test_unprep_without_later_prep_rejected(self):
        self.check(self.ours(second=False), self.c(second=False), False, "no C site")

    def test_unprep_wrong_predicate_rejected(self):
        for p in (lambda a, b: a, lambda a, b: b, lambda a, b: 1, lambda a, b: a & (1 - b)):
            self.check(self.ours(lambda a, b, r, p=p: [self.ryv(3, -self.T1, 6, p(a, b), r)]), self.c(), False)

    def test_unprep_twice_rejected(self):
        # the earlier prep is undone once: a second adjoint finds the first un-prep as the latest gate
        twice = lambda a, b, r: [self.ryv(3, -self.T1, 6, a & b, r)] * 2  # noqa: E731
        self.check(self.ours(twice), self.c(), False)

    def test_unprep_of_unmatched_gate_rejected(self):
        # the "earlier prep" has no C reach (C lacks f:0): its adjoint is no un-prep
        self.check(self.ours(), self.c(first=False), False)


class PreValue(unittest.TestCase):
    """Owner ruling 2026-11-02 on cq-3o3v: each Ry acts on a rail whose basis value just before the
    gate (the record's "pre") equals the C register's value at the matching cq_theta site before the
    C side substituted it (the site event's "pre"); against the reference both sides' pre-values
    agree. m3's shape: x (h=1) = a; then r (h=3, i32) is set to 5 and prepared Ry(0.5) when a (C
    site f:1, chosen value b). The value after the gate is the substituted reach's on every side, so
    a wrong value under the Ry is visible only through "pre"."""

    @staticmethod
    def site(fn, site, angle, reg, pre):
        return {"ev": "site", "fn": fn, "site": site, "kind": "theta", "angle": ang(angle), "reg": hex(reg),
                "pre": hex(pre)}

    def c(self):
        return [RunResult(side="c", sample={"call": 0, "args": [s & 1, s >> 1]}, outputs={"ret": [], "end": "ret"},
                          measured=[], rotations=[self.site("f", 0, 1.0, s & 1, 0)]
                          + ([self.site("f", 1, 0.5, s >> 1, 5)] if s & 1 else []),
                          kept=None, clean=None, violations=[]) for s in range(4)]

    @staticmethod
    def ours(pre_r, name="o"):
        """pre_r(a, b): our r's value just before its Ry."""
        return side(name, lambda a, b, s: dict(
            rots=[dict(ry(1, 1.0), w="i1", v=hex(a), pre="0x0"),
                  dict(ry(3, 0.5, [7], [a]), w="i32", v=hex(b if a else 0),
                       **({"pre": hex(pre_r(a, b))} if a else {}))],
            kept=[keep(1, a), keep(3, b if a else 0, "i32")]))

    def check(self, ours, other, against, equal, needle=None):
        r = compare(ours, other, QKEY, against)
        self.assertEqual(r.equal, equal, r.reasons)
        if needle:
            self.assertTrue(any(needle in x for x in r.reasons), r.reasons)

    def test_equal_pre_value(self):
        self.check(self.ours(lambda a, b: 5), self.c(), "c", True)
        self.check(self.ours(lambda a, b: 5), self.ours(lambda a, b: 5, "r"), "ref", True)

    def test_wrong_pre_value_against_c_rejected(self):
        # m3's old lowering: r = 5 as xorc 5 into a rail an earlier Ry left at another value
        for pre in (lambda a, b: 0, lambda a, b: 4, lambda a, b: 5 ^ b):
            self.check(self.ours(pre), self.c(), "c", False, "no lowered gate with that predicate, angle and register")

    def test_wrong_pre_value_against_ref_rejected(self):
        self.check(self.ours(lambda a, b: 4), self.ours(lambda a, b: 5, "r"), "ref", False, "rotation list differs")
        self.check(self.ours(lambda a, b: 5 ^ b), self.ours(lambda a, b: 5, "r"), "ref", False,
                   "rotation list differs")

    def test_pre_value_nan_insensitive_against_c(self):
        nan1, nan2 = 0x7ff8000000000000, 0x7ff8000000000001
        c = [RunResult(side="c", sample={"call": 0, "args": [s & 1, s >> 1]}, outputs={"ret": [], "end": "ret"},
                       measured=[], rotations=[self.site("f", 0, 1.0, s, nan1)], kept=None, clean=None,
                       violations=[]) for s in range(4)]

        def ours(pre):
            return side("o", lambda a, b, s: dict(rots=[dict(ry(1, 1.0), w="f64", v=hex(s), pre=hex(pre))],
                                                  kept=[keep(1, s, "f64")]))
        self.check(ours(nan2), c, "c", True)
        self.check(ours(0), c, "c", False)


class MeasuredGlobalPhase(unittest.TestCase):
    """Owner ruling 2026-11-02 on cq-459d: the global-phase exclusion covers a classical-angle phase
    whose predicate is a function of the outcomes measured before it (and the classical arguments).
    Q6/S4's shape: x (h=1) = a is measured (outcome m = a), then `if (m) cq_phi(0.9)`; b is another
    quantum input (h=2), never measured. "nmeas": the measurements before the event."""

    @staticmethod
    def phi(angle, nmeas):
        return {"ev": "site", "fn": "f", "site": 3, "kind": "phi", "angle": ang(angle), "reg": None, "nmeas": nmeas}

    def c(self, pred=lambda a, b: a, nmeas=1):
        return [RunResult(side="c", sample={"call": 0, "args": [s & 1, s >> 1]}, outputs={"ret": [], "end": "ret"},
                          measured=[{"h": None, "w": "i1", "v": hex(s & 1)}],
                          rotations=[self.phi(0.9, nmeas)] if pred(s & 1, s >> 1) else [],
                          kept=None, clean=None, violations=[]) for s in range(4)]

    @staticmethod
    def ours(rots=lambda a, b: [], name="o"):
        return side(name, lambda a, b, s: dict(rots=rots(a, b), kept=[keep(1, a, "i1", "measured"), keep(2, b)],
                                               measured=[{"h": 1, "w": "i1", "v": hex(a)}]))

    def check(self, ours, other, against, equal):
        r = compare(ours, other, QKEY, against)
        self.assertEqual(r.equal, equal, r.reasons)

    def test_phase_on_outcome_dropped_against_c(self):
        # fails before cq-459d: "C site f:3 (phi, …) has no lowered gate"
        self.check(self.ours(), self.c(), "c", True)
        # ours keeps it on the measured flag, the C program has none: whether a side emits it is not compared
        self.check(self.ours(lambda a, b: [dict(ph(1, a, 0.9), nmeas=1)]), self.c(lambda a, b: 0), "c", True)

    def test_phase_on_outcome_dropped_against_ref(self):
        self.check(self.ours(), self.ours(lambda a, b: [dict(ph(1, a, 0.9), nmeas=1)], "r"), "ref", True)

    def test_phase_before_the_measurement_compared(self):
        self.check(self.ours(), self.c(nmeas=0), "c", False)
        self.check(self.ours(), self.ours(lambda a, b: [dict(ph(1, a, 0.9), nmeas=0)], "r"), "ref", False)

    def test_phase_on_unmeasured_value_compared(self):
        self.check(self.ours(), self.c(lambda a, b: a & b), "c", False)
        self.check(self.ours(), self.ours(lambda a, b: [dict(ph(5, a & b, 0.9), nmeas=1)], "r"), "ref", False)


class COraclePhaseTotal(unittest.TestCase):
    """Bead cq-3q60 (CR §6 item 2): against the C oracle the phases are a total, as against the
    reference: ours may split or merge the C program's cq_phi reaches. Ry(1.0) on a (h=1, C site f:0),
    Ry(2.0) on b (h=2, C site f:1), then phases."""

    @staticmethod
    def site(site, kind, angle, reg=None):
        return {"ev": "site", "fn": "f", "site": site, "kind": kind, "angle": ang(angle),
                "reg": None if reg is None else hex(reg)}

    def c(self, phis, between=lambda a, b: []):
        """phis(a, b) -> [(site, angle)] after both Ry; between(a, b) the same between them."""
        return side("c", lambda a, b, s: dict(
            rots=[self.site(0, "theta", 1.0, a)] + [self.site(k, "phi", t) for k, t in between(a, b)]
            + [self.site(1, "theta", 2.0, b)] + [self.site(k, "phi", t) for k, t in phis(a, b)], kept=[]))

    @staticmethod
    def ours(phs, between=lambda a, b: []):
        return side("o", lambda a, b, s: dict(rots=[ry(1, 1.0)] + between(a, b) + [ry(2, 2.0)] + phs(a, b),
                                              kept=[keep(1, a), keep(2, b)]))

    def check(self, ours, c, equal, needle=None):
        r = compare(ours, c, QKEY, "c")
        self.assertEqual(r.equal, equal, r.reasons)
        if needle:
            self.assertTrue(any(needle in x for x in r.reasons), r.reasons)

    def test_merged_disjoint_reaches_accepted(self):
        # the bead's repro: C P(0.5) at site A on a&b and at site B on a&!b; ours one P(0.5) on a
        c = self.c(lambda a, b: ([(5, 0.5)] if a & b else []) + ([(6, 0.5)] if a & (1 - b) else []))
        self.check(self.ours(lambda a, b: [ph(7, a, 0.5)]), c, True)

    def test_split_reach_accepted(self):
        c = self.c(lambda a, b: [(5, 0.5)] if a & b else [])
        self.check(self.ours(lambda a, b: [ph(7, a & b, 0.25), ph(8, a & b, 0.25)]), c, True)

    def test_total_differs_rejected(self):
        c = self.c(lambda a, b: ([(5, 0.5)] if a & b else []) + ([(6, 0.5)] if a & (1 - b) else []))
        self.check(self.ours(lambda a, b: [ph(7, a & b, 0.5)]), c, False, "the phase totals differ")
        self.check(self.ours(lambda a, b: [ph(7, a | b, 0.5)]), c, False, "the phase totals differ")
        self.check(self.ours(lambda a, b: [ph(7, a, 0.25)]), c, False, "the phase totals differ")

    def test_phase_moved_across_a_reading_ry_rejected(self):
        # C: P(0.5) on a&b after the Ry on b; ours puts it before that Ry: it reads b
        c = self.c(lambda a, b: [(5, 0.5)] if a & b else [])
        self.check(self.ours(lambda a, b: [], lambda a, b: [ph(7, a & b, 0.5)]), c, False, "the phase totals differ")

    def test_phase_moved_across_an_independent_ry_accepted(self):
        c = self.c(lambda a, b: [(5, 0.5)] if a else [])
        self.check(self.ours(lambda a, b: [], lambda a, b: [ph(7, a, 0.5)]), c, True)
        c = self.c(lambda a, b: [], lambda a, b: [(5, 0.5)] if a else [])
        self.check(self.ours(lambda a, b: [ph(7, a, 0.5)]), c, True)

    def test_global_total_accepted(self):
        c = self.c(lambda a, b: [(5, 0.3)])
        self.check(self.ours(lambda a, b: [ph(7, a, 0.3), ph(8, 1 - a, 0.3)]), c, True)
        self.check(self.ours(lambda a, b: []), c, True)


class HostOutput(unittest.TestCase):
    """Host output (cq-e4jk): outputs["stdout"] and outputs["effects"] are compared against both
    oracles; against "c" the C side's are a prefix of ours on a capped sample (exact on an ended one,
    cq-64lv). Shaped like AbortRule's 45: x = s,
    abort on x == 3."""

    RM = {"name": "remove", "args": [{"s": "/tmp/cq_x"}]}

    def ours(self, out=lambda s: f"x={s}\n", fx=lambda s: [], side="o"):
        a = AbortRule().ours()
        return [dataclasses.replace(r, side=side, outputs=dict(r.outputs, stdout=out(s), effects=fx(s), exit=0))
                for s, r in enumerate(a)]

    def c(self, out=lambda s: f"x={s}\n", fx=lambda s: []):
        return [dataclasses.replace(r, outputs=dict(r.outputs, stdout=out(s), effects=fx(s)))
                for s, r in enumerate(AbortRule().c())]

    def check(self, ours, other, against, equal, needle=None):
        r = compare(ours, other, QKEY, against)
        self.assertEqual(r.equal, equal, r.reasons)
        if needle:
            self.assertTrue(any(needle in x for x in r.reasons), r.reasons)

    def test_equal_passes(self):
        self.check(self.ours(), self.ours(side="r"), "ref", True)
        self.check(self.ours(), self.c(), "c", True)

    def test_stdout_differs(self):
        # m5/47: printf of a literal instead of the register
        bad = self.ours(out=lambda s: "x=7\n")
        self.check(bad, self.ours(side="r"), "ref", False, "host stdout differs")
        self.check(bad, self.c(), "c", False, "host stdout differs")

    def test_effect_dropped(self):
        # m4/102: the remove() entry deleted
        want = lambda s: [self.RM] if s & 1 else []
        self.check(self.ours(), self.ours(side="r", fx=want), "ref", False, "host effects differ")
        self.check(self.ours(), self.c(fx=want), "c", False, "host effects differ")
        self.check(self.ours(fx=want), self.c(fx=want), "c", True)

    def test_effect_argument_compared(self):
        other = lambda s: [{"name": "remove", "args": [{"s": "/tmp/cq_y"}]}]
        self.check(self.ours(fx=lambda s: [self.RM]), self.c(fx=other), "c", False, "host effects differ")
        r6 = lambda w: (lambda s: [{"name": "raise", "args": [{"w": w, "v": "0x6"}]}])
        self.check(self.ours(fx=r6("i32")), self.c(fx=r6("i32")), "c", True)

    def test_exact_on_ended_sample(self):
        # owner ruling 2026-11-02 (cq-64lv): sample 3 ends (abort); every host effect after the abort is a
        # tape entry the backend drops, so ours must print and act exactly as C did (before: a prefix)
        more = lambda s: f"x={s}\n" + ("after\n" if s == 3 else "")
        self.check(self.ours(out=more), self.c(), "c", False, "host stdout differs")
        self.check(self.ours(out=more), self.ours(side="r"), "ref", False, "host stdout differs")
        extra = lambda s: [self.RM] if s == 3 else []
        self.check(self.ours(fx=extra), self.c(), "c", False, "host effects differ")
        less = lambda s: "" if s == 3 else f"x={s}\n"
        self.check(self.ours(out=less), self.c(), "c", False, "host stdout differs")
        early = lambda s: f"x={s}\nmore\n" if s == 1 else f"x={s}\n"
        self.check(self.ours(out=early), self.c(), "c", False, "host stdout differs")

    def test_prefix_on_capped_sample(self):
        # a capped sample (the a_K rule): the circuit runs on past the cut, so C's output is a prefix
        A = AKRule()
        T = A.CAP

        def ours(more):
            return [dataclasses.replace(r, outputs=dict(r.outputs, stdout="x\n" + (more if T[s] > A.K else "")))
                    for s, r in enumerate(A.ours(T))]
        c = [dataclasses.replace(r, outputs=dict(r.outputs, stdout="x\n")) for r in A.c_side(T)]
        self.check(ours("after\n"), c, "c", True)
        self.check(ours(""), c, "c", True)
        bad = [dataclasses.replace(r, outputs=dict(r.outputs, stdout="y\n")) for r in ours("")]
        self.check(bad, c, "c", False, "host stdout differs")

    def test_effect_sequence_against_both(self):
        # rulings Q8: any bodiless callee is logged by both sides; a name, a field or the order differs
        fx = lambda s: [{"name": "putchar", "args": [{"w": "i32", "v": hex(s)}]}]
        self.check(self.ours(fx=fx), self.ours(side="r", fx=fx), "ref", True)
        self.check(self.ours(fx=fx), self.c(fx=fx), "c", True)
        bad = lambda s: [{"name": "putchar", "args": [{"w": "i32", "v": "0x7"}]}]
        self.check(self.ours(fx=bad), self.ours(side="r", fx=fx), "ref", False, "host effects differ")
        self.check(self.ours(fx=bad), self.c(fx=fx), "c", False, "host effects differ")
        name = lambda s: [{"name": "fputc", "args": [{"w": "i32", "v": hex(s)}]}]
        self.check(self.ours(fx=name), self.c(fx=fx), "c", False, "host effects differ")
        two = lambda s: [{"name": "a", "args": []}, {"name": "b", "args": []}]
        owt = lambda s: [{"name": "b", "args": []}, {"name": "a", "args": []}]
        self.check(self.ours(fx=two), self.ours(side="r", fx=owt), "ref", False, "host effects differ")

    def test_event_sequence_against_the_reference(self):
        # rulings Q8: name, predicate, fields, order, performed; never the handles or the class
        e = lambda pred, v: {"seq": 0, "kind": "effect", "pred": pred, "performed": bool(pred), "name": "b",
                             "fields": [{"w": "i32", "v": hex(v)}]}
        def tape(f):
            return [dataclasses.replace(r, outputs=dict(r.outputs, tape=f(s))) for s, r in enumerate(self.ours(side="r"))]
        same = tape(lambda s: [e(s & 1, s)])
        self.check(same, tape(lambda s: [e(s & 1, s)]), "ref", True)
        self.check(same, tape(lambda s: [e(1, s)]), "ref", False, "event sequence differs")
        self.check(same, tape(lambda s: [e(s & 1, s + 1)]), "ref", False, "event sequence differs")
        self.check(same, tape(lambda s: []), "ref", False, "event sequence differs")
        # cq-92sw6: a run keeps its sequence packed (run._result); packed and listed read alike
        from cqcheck.compare import tape_pack
        packed = [dataclasses.replace(r, outputs=dict(r.outputs, tape=tape_pack(r))) for r in same]
        self.check(packed, same, "ref", True)
        self.check(packed, tape(lambda s: [e(1, s)]), "ref", False, "event sequence differs")

    def test_capture_compared(self):
        fx = lambda cap: (lambda s: [{"name": "fwrite", "args": [{"w": "i64", "v": "0x0", "cap": cap}]}])
        self.check(self.ours(fx=fx("ab")), self.c(fx=fx("ab")), "c", True)
        self.check(self.ours(fx=fx("ab")), self.c(fx=fx("ac")), "c", False, "host effects differ")
        self.check(self.ours(fx=fx("ab")), self.ours(side="r", fx=fx("ac")), "ref", False, "host effects differ")

    def test_unplaced_pointer_field_against_c(self):
        # a libc stream: both non-null is equal against C, a null one is not; bit for bit against the reference
        fx = lambda v, p: (lambda s: [{"name": "fputs", "args": [dict({"w": "i64", "v": hex(v)}, **({"p": 1} if p else {}))]}])
        self.check(self.ours(fx=fx(0x7000, 0)), self.c(fx=fx(0x8000, 1)), "c", True)
        self.check(self.ours(fx=fx(0, 0)), self.c(fx=fx(0x8000, 1)), "c", False, "host effects differ")
        self.check(self.ours(fx=fx(0x7000, 0)), self.c(fx=fx(0x8000, 0)), "c", False, "host effects differ")

    def test_deviation_flag_drops_nothing(self):
        # owner ruling 2026-11-12 item 4: no sample is dropped for a deferred result; a stale flag is ignored
        ours = [dataclasses.replace(r, measured=[dict(m, v="0x9") for m in r.measured]) for r in self.ours()]
        dev = [dataclasses.replace(r, outputs=dict(r.outputs, deviation=True)) for r in ours]
        self.assertFalse(compare(dev, self.c(), QKEY, "c").equal)
        self.assertFalse(compare(ours, self.c(), QKEY, "c").equal)

    def test_q2_not_compared_against_c_only(self):
        # rulings Q2: a sample whose host callee got a pointer into a QUANTUM object is not compared against C; the C
        # program's record decides and ours only narrows it (cq-auqs3); when that leaves none, nothing against C is
        # judged (the wrong measured value is not a reason) and stats["compared"] is 0, the caller's PASS (STRUCTURE
        # ONLY) (owner ruling 2026-11-12 "verdict for excluded inputs"); the reference comparison stands
        import cqcheck.compare as cmp
        ours = [dataclasses.replace(r, measured=[dict(m, v="0x9") for m in r.measured]) for r in self.ours()]
        hit = [{"name": "gmtime_r", "addr": "0x200000000010"}]
        q2 = [dataclasses.replace(r, outputs=dict(r.outputs, q2=hit)) for r in ours]
        cq2 = [dataclasses.replace(r, outputs=dict(r.outputs, q2=hit)) for r in self.c()]
        st = {}
        reasons = cmp.compare(q2, cq2, "c", classical_key=QKEY, stats=st)
        self.assertEqual(st["compared"], 0)
        self.assertEqual(len(st["q2"]), len(q2))
        self.assertEqual(reasons, [])
        one = [q2[0]] + list(self.ours()[1:])
        st = {}
        self.assertEqual(cmp.compare(one, cq2, "c", classical_key=QKEY, stats=st), [])
        self.assertEqual(st["compared"], len(one) - 1)
        self.check(q2, self.ours(side="r"), "ref", False)
        # a record on our side alone (the C program's object holds no rail) excludes nothing: the wrong value FAILs
        st = {}
        self.assertNotEqual(cmp.compare(q2, self.c(), "c", classical_key=QKEY, stats=st), [])
        self.assertEqual((st["compared"], st["q2"]), (len(q2), []))
        # a record on the C side alone (no host call of ours saw a QUANTUM object) is compared too
        st = {}
        self.assertNotEqual(cmp.compare(ours, cq2, "c", classical_key=QKEY, stats=st), [])
        self.assertEqual(st["compared"], len(ours))

    def test_deferred_read_not_compared_against_c_only(self):
        # owner rulings 2026-11-12 cq-dbtpi and Q2 partial exclusion: a sample on which the C program reads a callee's
        # result (outputs["hsread"]) whose entry ours deferred with a result rail (outputs["deferred_r"]) is not compared;
        # either record alone, or for different callees, excludes nothing; none left: no reason against C, compared 0
        import cqcheck.compare as cmp
        ours = [dataclasses.replace(r, measured=[dict(m, v="0x9") for m in r.measured]) for r in self.ours()]
        dr = [dataclasses.replace(r, outputs=dict(r.outputs, deferred_r=["ftell"])) for r in ours]
        cr = [dataclasses.replace(r, outputs=dict(r.outputs, hsread=["ftell"])) for r in self.c()]
        st = {}
        reasons = cmp.compare(dr, cr, "c", classical_key=QKEY, stats=st)
        self.assertEqual((st["compared"], len(st["deferred"])), (0, len(dr)))
        self.assertEqual(reasons, [])
        one = [dr[0]] + list(self.ours()[1:])
        st = {}
        self.assertEqual(cmp.compare(one, cr, "c", classical_key=QKEY, stats=st), [])
        self.assertEqual((st["compared"], len(st["deferred"])), (len(one) - 1, 1))
        for o, c in ((dr, self.c()), (ours, cr),
                     (dr, [dataclasses.replace(r, outputs=dict(r.outputs, hsread=["fwide"])) for r in self.c()])):
            st = {}
            self.assertNotEqual(cmp.compare(o, c, "c", classical_key=QKEY, stats=st), [])
            self.assertEqual((st["compared"], st["deferred"]), (len(o), []))
        self.check(dr, self.ours(side="r"), "ref", False)

    def test_excluded_inputs_judged_on_the_lowered_run_alone(self):
        # owner ruling 2026-11-12 "verdict for excluded inputs" (CR §6): an excluded input (Q2 or cq-dbtpi) stays in the
        # run; our violations (uncomputation among them), the frees and the leak rule are judged on it and FAIL; what
        # needs C (here a wrong measured value) is not. The planted faults: a dirty free, a garbage rail live at exit, an
        # _unc that did not leave 0 (core.c's violation)
        import cqcheck.compare as cmp
        ours = [dataclasses.replace(r, measured=[dict(m, v="0x9") for m in r.measured]) for r in self.ours()]
        hit = [{"name": "gmtime_r", "addr": "0x200000000010"}]
        q2 = [dataclasses.replace(r, outputs=dict(r.outputs, q2=hit)) for r in ours]
        cq2 = [dataclasses.replace(r, outputs=dict(r.outputs, q2=hit)) for r in self.c()]
        dr = [dataclasses.replace(r, outputs=dict(r.outputs, deferred_r=["ftell"])) for r in ours]
        cr = [dataclasses.replace(r, outputs=dict(r.outputs, hsread=["ftell"])) for r in self.c()]
        dirty = lambda rs: [dataclasses.replace(r, clean=list(r.clean or []) + [{"h": 99, "v": "0x5", "known": 0}])
                            for r in rs]
        leak = lambda rs: [dataclasses.replace(r, kept=list(r.kept or []) + [keep(98, 5, "i32", "garbage")]) for r in rs]
        unc = lambda rs: [dataclasses.replace(r, violations=[{"what": "unc_nonzero", "h": 97, "msg": "planted"}])
                          for r in rs]
        for o, c in ((q2, cq2), (dr, cr)):
            st = {}
            self.assertEqual(cmp.compare(o, c, "c", classical_key=QKEY, stats=st), [])
            self.assertEqual(st["compared"], 0)
            for plant, needle in ((dirty, "not in a known basis state"), (leak, "a leak; cq-tt2j"),
                                  (unc, "violations on our side")):
                st = {}
                reasons = cmp.compare(plant(o), c, "c", classical_key=QKEY, stats=st)
                self.assertEqual(st["compared"], 0)
                self.assertTrue(reasons and all(needle in x for x in reasons), (plant, reasons))
            # one excluded sample with the fault, the others compared and equal: the fault still FAILs
            mixed = dirty(o[:1]) + list(self.ours()[1:])
            self.assertTrue(any("not in a known basis state" in x for x in
                                cmp.compare(mixed, c, "c", classical_key=QKEY, stats={})))

    def test_pointer_field_relational(self):
        # CR §6: host addresses differ per run; a pointer into one object reads as (object, offset)
        def fx(base):
            return lambda s: [{"name": "fputs", "args": [{"w": "i64", "v": hex(base + s)}]}]
        def ob(rs, base):
            return [dataclasses.replace(r, outputs=dict(r.outputs, objects=[{"name": ".str", "addr": hex(base), "size": 8}]))
                    for r in rs]
        a, b = 0x100001000, 0x200002000
        self.check(ob(self.ours(fx=fx(a)), a), ob(self.ours(side="r", fx=fx(b)), b), "ref", True)
        other = lambda s: [{"name": "fputs", "args": [{"w": "i64", "v": hex(b + (s ^ 1))}]}]
        self.check(ob(self.ours(fx=fx(a)), a), ob(self.ours(side="r", fx=other), b), "ref", False, "host effects differ")


class Memory(unittest.TestCase):
    """CR §6 item 1: a named output that lives in memory is read from the bus at exit."""

    @staticmethod
    def with_mem(rs, mem, extra=None):
        return [dataclasses.replace(r, outputs=dict(r.outputs or {}, mem=mem(i), **(extra or {})))
                for i, r in enumerate(rs)]

    def base(self, name):
        return side(name, ref_ab())

    def test_equal(self):
        mem = lambda s: [{"name": "dst", "addr": "0x1000", "w": "i32", "v": hex(s)}]
        c = compare(self.with_mem(self.base("o"), mem), self.with_mem(self.base("r"), mem), QKEY, "ref")
        self.assertTrue(c.equal, c.reasons)

    def test_byte_differs_and_is_named(self):
        mem = lambda s: [{"name": "dst", "addr": "0x1000", "w": "i32", "v": hex(s)}]
        bad = lambda s: [{"name": "dst", "addr": "0x1000", "w": "i32", "v": hex(s | 0x100)}]
        c = compare(self.with_mem(self.base("o"), bad), self.with_mem(self.base("r"), mem), QKEY, "ref")
        self.assertFalse(c.equal)
        self.assertTrue(any("memory output dst differs at byte 1" in r for r in c.reasons), c.reasons)

    def test_a_missing_output_differs(self):
        mem = lambda s: [{"name": "dst", "addr": "0x1000", "w": "i32", "v": "0x0"}]
        c = compare(self.base("o"), self.with_mem(self.base("r"), mem), QKEY, "ref")
        self.assertFalse(c.equal)
        self.assertTrue(any("exists only on the other side" in r for r in c.reasons), c.reasons)
        c = compare(self.with_mem(self.base("o"), mem), self.base("r"), QKEY, "ref")
        self.assertTrue(any("exists only on the our side" in r for r in c.reasons), c.reasons)

    def test_split_and_whole_agree(self):
        # one event for the object or one per cell: compared per (name, byte offset)
        whole = lambda s: [{"name": "x", "addr": "0x1001", "w": "i16", "v": "0x0201"}]
        cells = lambda s: [{"name": "x", "addr": "0x1001", "off": 0, "w": "i8", "v": "0x01"},
                           {"name": "x", "addr": "0x1002", "off": 1, "w": "i8", "v": "0x02"}]
        c = compare(self.with_mem(self.base("o"), whole), self.with_mem(self.base("r"), cells), QKEY, "ref")
        self.assertTrue(c.equal, c.reasons)

    def test_pointer_cell_reads_relationally(self):
        # a cell holding &obj+4: other address, same object and offset
        def mem(p, g):
            return lambda s: [{"name": "cell", "addr": hex(g), "w": "i64", "v": hex(p + 4)},
                              {"name": "obj", "addr": hex(p), "w": "i64", "v": "0x0"}]
        a, b = 0x100001000, 0x200002000
        c = compare(self.with_mem(self.base("o"), mem(a, a + 16)), self.with_mem(self.base("r"), mem(b, b + 32)), QKEY, "ref")
        self.assertTrue(c.equal, c.reasons)
        wrong = lambda s: [{"name": "cell", "addr": hex(b + 32), "w": "i64", "v": hex(b + 8)},
                           {"name": "obj", "addr": hex(b), "w": "i64", "v": "0x0"}]
        c = compare(self.with_mem(self.base("o"), mem(a, a + 16)), self.with_mem(self.base("r"), wrong), QKEY, "ref")
        self.assertFalse(c.equal)

    def test_a_data_word_is_not_a_pointer(self):
        # two ints (3, 1) look like an address of the image: nothing but a known range makes a pointer
        mem = lambda v: (lambda s: [{"name": "pair", "addr": "0x2000", "w": "i64", "v": hex(v)}])
        c = compare(self.with_mem(self.base("o"), mem(0x100000003)), self.with_mem(self.base("r"), mem(0x100000004)), QKEY, "ref")
        self.assertFalse(c.equal)

    def test_c_side_compared_and_not_on_a_capped_sample(self):
        ab = AbortRule()
        mem = lambda s: [{"name": "dst", "addr": "0x1000", "w": "i32", "v": hex(s)}]
        bad = lambda s: [{"name": "dst", "addr": "0x1000", "w": "i32", "v": "0x7"}]
        c = compare(self.with_mem(ab.ours(), bad), self.with_mem(ab.c(), mem), QKEY, "c")
        self.assertFalse(c.equal)
        self.assertTrue(any("memory output dst" in r for r in c.reasons), c.reasons)
        # the ended sample s = 3 has no outputs: ours may hold what it likes there
        ended = lambda s: mem(s) if s != 3 else []
        c = compare(self.with_mem(ab.ours(), mem), self.with_mem(ab.c(), ended), QKEY, "c")
        self.assertTrue(c.equal, c.reasons)

    def test_heap_pointer_class_against_c(self):
        # a local lives on the C stack and in our arena: one class against C, the offset against ref
        def res(rs, addr, lo, hi):
            return [dataclasses.replace(r, outputs=dict(r.outputs or {},
                    mem=[{"name": "cell", "addr": "0x1000", "w": "i64", "v": hex(addr)}],
                    regions=[{"name": "stack" if lo > 1 << 40 else "heap", "lo": hex(lo), "hi": hex(hi)}])) for r in rs]
        ab = AbortRule()
        c = compare(res(ab.ours(), 0x300000010, 0x300000000, 0x300010000),
                    res(ab.c(), (1 << 44) + 8, 1 << 44, (1 << 44) + 4096), QKEY, "c")
        self.assertTrue(c.equal, c.reasons)
        o = res(side("o", ref_ab()), 0x300000010, 0x300000000, 0x300010000)
        r = res(side("r", ref_ab()), 0x500000018, 0x500000000, 0x500010000)
        self.assertFalse(compare(o, r, QKEY, "ref").equal)

    def test_data_word_in_the_arena_is_data(self):
        # cq-6b2cc: (ours, C) word of a global; the arena is ours alone, "g" and "h" name objects on each side
        arena, g_o, h_o, g_c, h_c = 1 << 45, 0x1000, 0x1100, 0x2000, 0x2100

        def res(rs, word, g, h, heap=False):
            return [dataclasses.replace(r, outputs=dict(r.outputs or {},
                    mem=[{"name": "cell", "addr": "0x8000", "w": "i64", "v": hex(word)}],
                    objects=[{"name": "g", "addr": hex(g), "size": 8}, {"name": "h", "addr": hex(h), "size": 8}],
                    regions=[{"name": "heap", "lo": hex(arena), "hi": hex(arena + (1 << 44))}] if heap else [])) for r in rs]

        def same(o, c):
            ab = AbortRule()
            return compare(res(ab.ours(), o, g_o, h_o, True), res(ab.c(), c, g_c, h_c), QKEY, "c")
        data = arena + 0x9c0000000a
        self.assertTrue(same(data, data).equal)                 # the same integer, in our arena
        self.assertFalse(same(data, data + 1).equal)            # another value
        self.assertFalse(same(data + 1, data).equal)
        self.assertTrue(same(g_o + 4, g_c + 4).equal)           # the same object and offset
        self.assertFalse(same(g_o, h_c).equal)                  # another object
        self.assertFalse(same(g_o, g_c + 4).equal)              # another offset
        self.assertFalse(same(g_o, 5).equal)                    # a pointer and a number
        self.assertFalse(same(data, g_c).equal)                 # our arena and an object of C's
        self.assertFalse(same(5, g_c).equal)


class RailSizedAllocation(unittest.TestCase):
    """CR §6: the kept rail n > K2 of a rail-sized allocation must read n > K2 on every input."""

    def run_(self, flag):
        rule = LeakRule()
        o = rule.ours(lambda a, b: [rule.leak(9, flag(a, b), "i1", "n>K2")] if flag else [])   # role n>K2: cq-0ldab
        c = rule.c_side()
        return o, [dataclasses.replace(r, outputs=dict(r.outputs, k2=[[9000 if s & 1 else 8, 4096]])) for s, r in enumerate(c)]

    def test_reads_the_predicate(self):
        o, c = self.run_(lambda a, b: a)
        r = compare(o, c, QKEY, "c")
        self.assertTrue(r.equal, r.reasons)

    def test_another_value_fails(self):
        o, c = self.run_(lambda a, b: b)
        r = compare(o, c, QKEY, "c")
        self.assertTrue(any("reads n > K2" in x for x in r.reasons), r.reasons)

    def test_no_rail_fails(self):
        o, c = self.run_(None)
        r = compare(o, c, QKEY, "c")
        self.assertTrue(any("reads n > K2" in x for x in r.reasons), r.reasons)


class FlatKept(unittest.TestCase):
    """CR §6 item 1, rule 5: tape slots and overtaken copies are kept rails; a free is legal iff the
    rail is classical-valued or reads 0 (rulings, "Every _unc must leave 0")."""

    def ref(self, name, extra=()):
        return side(name, lambda a, b, s: dict(rots=[ry(1, 1.0), ry(2, 2.0)],
                                               kept=[keep(1, a), keep(2, b)] + [e(a, b) for e in extra]))

    def test_tape_slot_in_the_multiset(self):
        slot = lambda a, b: keep(50, a, "i32", "tape_slot")
        c = compare(self.ref("o", [slot]), self.ref("r", [slot]), QKEY, "ref")
        self.assertTrue(c.equal, c.reasons)
        c = compare(self.ref("o"), self.ref("r", [slot]), QKEY, "ref")
        self.assertFalse(c.equal)
        self.assertTrue(any("are not kept on our side" in r for r in c.reasons), c.reasons)

    def test_displaced_value_counts(self):
        one = lambda a, b: keep(50, a, "i32", "tape_slot")
        two = lambda a, b: keep(50, b, "i32", "tape_slot")
        self.assertFalse(compare(self.ref("o", [one]), self.ref("r", [two]), QKEY, "ref").equal)

    def test_kept_address_rail_relational(self):
        def run_(name, base):
            rs = self.ref(name, [lambda a, b: keep(60, base + 4 * a, "i64", "store_kept")])
            return [dataclasses.replace(r, outputs={"objects": [{"name": "g", "addr": hex(base), "size": 8}]}) for r in rs]
        a, b = run_("o", 0x100001000), run_("r", 0x200002000)
        c = compare(a, b, QKEY, "ref")
        self.assertTrue(c.equal, c.reasons)
        shift = [dataclasses.replace(r, kept=[dict(k, v=hex(int(k["v"], 16) + 8)) if k["h"] == 60 else k for k in r.kept])
                 for r in b]
        self.assertFalse(compare(a, shift, QKEY, "ref").equal)

    def test_compact_rows_compare_as_their_rails(self):
        # run._compact_kept: a K2 copy's thousands of slots as rows; the multiset is the rails'
        from cqcheck.run import _compact_kept
        def side_(name, hi):
            def build(a, b, s):
                live = [dict(keep(100 + i, a if i == hi else 0, "i8", "tape_slot"), known=True) for i in range(8)]
                return dict(rots=[ry(1, 1.0), ry(2, 2.0)], kept=[keep(1, a), keep(2, b)] + _compact_kept(live))
            return side(name, build)
        self.assertLess(len(side_("o", 3)[0].kept), 2 + 8)
        c = compare(side_("o", 3), side_("r", 5), QKEY, "ref")      # same multiset at other handles: rails rename
        self.assertTrue(c.equal, c.reasons)
        other = side("r", lambda a, b, s: dict(rots=[ry(1, 1.0), ry(2, 2.0)], kept=[keep(1, a), keep(2, b)]
                                               + [keep(100 + i, b if i == 3 else 0, "i8", "tape_slot") for i in range(8)]))
        self.assertFalse(compare(side_("o", 3), other, QKEY, "ref").equal)

    def test_free_of_a_classical_valued_rail_with_any_value(self):
        ok = side("o", lambda a, b, s: dict(rots=[ry(1, 1.0), ry(2, 2.0)], kept=[keep(1, a), keep(2, b)],
                                            clean=[{"h": 9, "v": "0x5", "known": 1}]))
        c = compare(ok, self.ref("r"), QKEY, "ref")
        self.assertFalse(any("known basis state" in r for r in c.reasons), c.reasons)

    def test_free_at_zero_not_classical_valued_is_legal_but_never_nonzero(self):
        clean = side("o", lambda a, b, s: dict(rots=[ry(1, 1.0), ry(2, 2.0)], kept=[keep(1, a), keep(2, b)],
                                               clean=[{"h": 9, "v": "0x0", "known": 0}]))
        self.assertFalse(any("known basis state" in r for r in compare(clean, self.ref("r"), QKEY, "ref").reasons))
        dirty = side("o", lambda a, b, s: dict(rots=[ry(1, 1.0), ry(2, 2.0)], kept=[keep(1, a), keep(2, b)],
                                               clean=[{"h": 9, "v": hex(a & b), "known": 0}]))
        self.assertTrue(any("known basis state" in r for r in compare(dirty, self.ref("r"), QKEY, "ref").reasons))


class KeptRows(unittest.TestCase):
    """cq-pckdl: a kept row of n rails (cqcheck.kept, any role) is read as its n rails, never expanded."""

    @staticmethod
    def rails(rows):
        from cqcheck import kept
        return [dict(kept.rail(r, h)) for r in rows for h in kept.handles(r)]

    def test_leak_rule_counts_rows_as_rails(self):
        from cqcheck.compare import _leaks
        rec = [{"loop": "f:%7", "act": a, "n": 2, "capped": False} for a in range(3)]
        c = LeakRule().c_side(rec)[0]
        rows = [{"h": 20, "n": 3, "step": 3, "w": "i1", "v": "0x1", "role": "a_K", "known": False},
                {"h": 29, "n": 2, "step": 3, "w": "i1", "v": "0x1", "role": "garbage", "known": False},
                {"h": 21, "n": 4, "step": 3, "w": "i64", "v": "0x7", "role": "garbage", "known": False},
                {"h": 22, "n": 9, "step": 3, "w": "i32", "v": "0x2", "role": "store_kept", "known": False}]
        for kept in (rows, self.rails(rows)):
            o = run("o", 0, [], kept)
            got = _leaks("s", o, c, False)
            self.assertEqual(len(got), 1)
            self.assertIn("leaves 6 rail(s)", got[0])           # the 2 garbage i1 rails (not the 3 a_K), the 4 i64
            self.assertIn("29 (i1 = 0x1, garbage)", got[0])
            self.assertNotIn("20 (i1", got[0])

    def test_shape_does_not_depend_on_the_rows(self):
        from cqcheck.compare import _shape_of
        rows = [{"h": 5, "n": 6, "step": 2, "w": "i32", "v": "0x0", "role": "tape_slot", "known": True},
                {"h": 6, "n": 3, "step": 2, "w": "i32", "v": "0x1", "role": "store_kept", "known": False}]
        self.assertEqual(_shape_of(run("o", 0, [], rows)), _shape_of(run("o", 0, [], self.rails(rows))))
        moved = [dict(rows[0], h=7), rows[1]]
        self.assertNotEqual(_shape_of(run("o", 0, [], rows)), _shape_of(run("o", 0, [], moved)))

    def test_handle_return_inside_a_row(self):
        from cqcheck.run import resolve_handle_rets
        rows = [{"h": 10, "n": 5, "step": 2, "w": "i32", "v": "0x9", "role": "garbage", "known": False}]
        r = run("o", 0, [], rows, outputs={"ret": [{"call": 0, "fn": "g", "v": {"w": "i32", "v": hex(14)}}]})
        got = resolve_handle_rets(r, ["g"])
        self.assertEqual(got.outputs["ret"][0]["v"], {"w": "i32", "v": "0x9"})
        self.assertEqual(sorted(e["h"] for e in self.rails(got.kept)), [10, 12, 14, 16, 18])
        self.assertEqual([e["h"] for e in got.kept if e.get("result")], [14])
        self.assertEqual(len(got.kept), 3)

    def test_exit_event_read_row_by_row(self):
        import io
        import json
        from cqcheck import run as run_mod
        live = [{"h": 1 + i, "n": 3, "step": 7, "w": "i32", "v": hex(i), "role": "tape_slot", "known": True}
                for i in range(50)]
        line = json.dumps({"ev": "exit", "live": live, "violations": 0, "host_flags": 32}, separators=(",", ":"))
        old = run_mod._LINE_CHUNK
        run_mod._LINE_CHUNK = 64
        try:
            got = list(run_mod._trace_events(io.StringIO('{"ev":"shot","k":0}\n' + line + "\n")))
            torn = list(run_mod._trace_events(io.StringIO(line[:-40])))
        finally:
            run_mod._LINE_CHUNK = old
        want = json.loads(line)
        self.assertEqual(got[1][1]["kept"], sorted(want["live"], key=lambda e: e["h"]))
        self.assertEqual((got[1][1]["violations"], got[1][1]["host_flags"]), (0, 32))
        self.assertEqual(torn[0][1]["ev"], run_mod._BAD)

    def test_patterns_read_as_their_rails(self):
        # core.c's chunks: a stretch written in full, then a def and its uses (cqcheck.kept)
        from cqcheck import kept
        from cqcheck.compare import _leaks, _shape_of
        row = lambda h, w, v, role, **k: dict({"h": h, "w": w, "v": v, "role": role, "known": True}, **k)
        live = [row(10, "i32", "0x0", "store_kept"), row(11, "i64", "0x5", "garbage", known=False),
                {"def": 0, "rows": [row(0, "i32", "0x0", "store_kept"), row(1, "i64", "0x5", "garbage", known=False)]},
                {"use": 0, "h": 20}, {"use": 0, "h": 30, "n": 3, "step": 10}]
        k = kept.build(live)
        flat = sorted(((e["h"], e["w"], e["role"]) for e in kept.expand(k)))
        self.assertEqual(flat, sorted([(b, "i32", "store_kept") for b in (10, 20, 30, 40, 50)]
                                      + [(b + 1, "i64", "garbage") for b in (10, 20, 30, 40, 50)]))
        singles = [dict(e) for e in kept.expand(k)]
        self.assertEqual(_shape_of(run("o", 0, [], k)), _shape_of(run("o", 0, [], singles)))
        ix = kept.KeptIndex(k)
        self.assertEqual(ix.get(41)["w"], "i64")
        self.assertIsNone(ix.get(42))
        c = LeakRule().c_side()[0]
        got = _leaks("s", run("o", 0, [], k), c, False)
        self.assertIn("leaves 5 rail(s)", got[0])
        marked = kept.mark_results(k, [31])
        self.assertEqual(sorted(e["h"] for e in kept.expand(marked)), sorted(e["h"] for e in singles))
        self.assertEqual([e["h"] for e, _ in kept.leaves(marked) if e.get("result")], [31])


class TripMeasurements(unittest.TestCase):
    """cq-45dm9: a measurement taken every trip on our side (40) against the C program's trips (12), one site, one value:
    the C measurements take our earliest ones, one embedding, no enumeration of the C(40, 12) shifted ones."""

    def test_in_order(self):
        from cqcheck import compare as C
        ours = RunResult(side="ours", sample={}, outputs={}, rotations=[], kept=None, clean=None, violations=[],
                         measured=[{"h": i, "w": "i8", "v": "0x3", "fn": "f", "site": 5} for i in range(40)])
        cside = RunResult(side="c", sample={}, outputs={}, rotations=[], kept=None, clean=None, violations=[],
                          measured=[{"h": None, "w": "i8", "v": "0x3", "cs": "f:4"} for _ in range(12)])
        opts, why = C._meas_options("k", ours, cside, False, False)
        self.assertEqual(why, [])
        self.assertEqual([sorted(m) for m, _ in opts], [list(range(12))])


if __name__ == "__main__":
    unittest.main()
