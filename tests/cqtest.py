"""Shared by the suites CMake registers one ctest test per unit (cq_add_unit_tests in the top CMakeLists.txt).

A runner lists its units (an entry and the checks made on it), each a key and a function returning its failure count:
  --list        print the keys, one per line (configure time: no plugin needed)
  --unit KEY    run that unit only, its outputs in a directory of its own (units run concurrently)
  --rest        run what is not a unit (the per-file checks), nothing else
  (neither)     every unit in order, then the rest: the suite as one test, as before

Sampling under ctest (owner: the correctness check is a smoke test, always light): CMake sets CQ_TEST_LIGHT=1 on these
tests; every §6 run the suite makes then passes `cqcheck user --light` (`light()`: no trip-count or totalization
search) and runs with CQ_QUICK=1 (sampling.quick_mode: 128 random quantum and 16 random classical samples per call
instead of 2048 and 64; edges, specials and the exhaustive set as before), set below for this process and its
children. CQ_TEST_FULL=1 in ctest's environment is an explicit opt-in to full sampling; no default path sets it.
"""
import os
import re
from pathlib import Path

LIGHT = os.environ.get("CQ_TEST_LIGHT") == "1" and os.environ.get("CQ_TEST_FULL") != "1"
if LIGHT:
    os.environ.setdefault("CQ_QUICK", "1")


def light() -> list:
    """['--light'] under ctest's light default, else []."""
    return ["--light"] if LIGHT else []


def add_args(ap) -> None:
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--list", action="store_true", help="print the unit keys and exit")
    g.add_argument("--unit", help="run only this unit (a key --list prints)")
    g.add_argument("--rest", action="store_true", help="run only the checks that are not a unit")


def unit_out(a, out: Path, key: str) -> Path:
    """The output directory of unit `key`: its own under --unit (tests run concurrently), else the suite's."""
    if not getattr(a, "unit", None):
        return out
    d = out / "units" / re.sub(r"[^\w.-]", "_", key)
    d.mkdir(parents=True, exist_ok=True)
    return d


def run(a, units, rest=None) -> int:
    """Dispatch --list / --unit / --rest / everything over `units` [(key, fn)] and `rest` (fn or None); the failure
    count (--list: 0)."""
    keys = [k for k, _ in units]
    dup = {k for k in keys if keys.count(k) > 1}
    if dup:
        raise SystemExit(f"cqtest: duplicate unit keys {sorted(dup)}")
    if a.list:
        print("\n".join(keys))
        return 0
    if a.unit:
        fn = dict(units).get(a.unit)
        if fn is None:
            raise SystemExit(f"cqtest: no unit {a.unit} (reconfigure: the unit list changed?)")
        return int(fn() or 0)
    if a.rest:
        return rest() if rest else 0
    return sum(int(fn() or 0) for _, fn in units) + (rest() if rest else 0)
