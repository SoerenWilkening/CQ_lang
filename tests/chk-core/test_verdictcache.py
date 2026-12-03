#!/usr/bin/env python3
"""The verdict cache of `cqcheck user` (checker/cqcheck/verdictcache.py): the same inputs replay the stored verdict byte
for byte; a changed lowered module, O1 module, flag, CQ* environment variable or checker source runs the check again;
an error, a timeout and CQCHECK_NO_VERDICT_CACHE store or read nothing. The cache is a temporary directory."""
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "checker"))

from cqcheck import verdictcache as V  # noqa: E402


class Unit(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="cq-verdict-")
        t = Path(self.tmp.name)
        self.saved = {k: os.environ.get(k) for k in ("CQE_CACHE", V.OFF_ENV, "CQ_TEST_KNOB")}
        os.environ["CQE_CACHE"] = str(t / "cache")
        os.environ.pop(V.OFF_ENV, None)
        os.environ.pop("CQ_TEST_KNOB", None)
        # a copy of the checker tree: editing a source must change the key
        self.repo = t / "repo"
        for d in ("checker", "bundle"):
            shutil.copytree(ROOT / d, self.repo / d, ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy(ROOT / "spec.lock", self.repo / "spec.lock")
        self.saved_repo, V.REPO = V.REPO, self.repo
        self.o1, self.low = t / "p.O1.ll", t / "p.lowered.ll"
        self.o1.write_text("define i32 @f() { ret i32 0 }\n")
        self.low.write_text("define i32 @f() { ret i32 1 }\n")
        self.calls = 0

    def tearDown(self):
        V.REPO = self.saved_repo
        for k, v in self.saved.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        self.tmp.cleanup()

    def check(self, args=None, rc=1):
        def run():
            self.calls += 1
            print(f"verdict {self.calls}")
            return rc
        return V.cached("user", args or {"entry": "f", "light": False}, {"o1": self.o1, "lowered": self.low}, run)

    def test_hit_and_misses(self):
        self.assertEqual(self.check(), 1)
        self.assertEqual((self.check(), self.calls), (1, 1))                # same inputs: replayed
        self.low.write_text("define i32 @f() { ret i32 2 }\n")
        self.check()
        self.assertEqual(self.calls, 2, "a changed lowered module misses")
        self.o1.write_text("define i32 @f() { ret i32 3 }\n")
        self.check()
        self.assertEqual(self.calls, 3, "a changed O1 module misses")
        self.check({"entry": "f", "light": True})
        self.assertEqual(self.calls, 4, "a changed flag misses")
        self.check({"entry": "g", "light": False})
        self.assertEqual(self.calls, 5, "another entry misses")
        os.environ["CQ_TEST_KNOB"] = "1"
        self.check()
        self.assertEqual(self.calls, 6, "a changed CQ* environment variable misses")
        src = self.repo / "checker" / "cqcheck" / "compare.py"
        src.write_text(src.read_text() + "\n# changed\n")
        self.check()
        self.assertEqual(self.calls, 7, "a changed checker source misses")
        rt = self.repo / "checker" / "rt" / "core.c"
        rt.write_text(rt.read_text() + "\n/* changed */\n")
        self.check()
        self.assertEqual(self.calls, 8, "a changed runtime source misses")
        self.check()
        self.assertEqual(self.calls, 8, "and then hits")
        from cqcheck import cachegc
        self.assertIn(Path(os.environ["CQE_CACHE"]) / "verdict", [d for d, _, _ in cachegc.containers()],
                      "cachegc prunes the verdict entries")

    def test_not_stored(self):
        self.check(rc=2)
        self.check(rc=2)
        self.assertEqual(self.calls, 2, "an internal error (exit 2) is never stored")
        def timed_out():
            self.calls += 1
            V.UNCACHEABLE.append("a lowered sample ended by timeout")
            return 1
        V.cached("user", {"entry": "t"}, {"o1": self.o1, "lowered": self.low}, timed_out)
        V.cached("user", {"entry": "t"}, {"o1": self.o1, "lowered": self.low}, timed_out)
        self.assertEqual(self.calls, 4, "a run with a timeout is never stored")
        os.environ[V.OFF_ENV] = "1"
        self.check()
        self.check()
        self.assertEqual(self.calls, 6, "CQCHECK_NO_VERDICT_CACHE=1 reads and stores nothing")
        self.assertFalse((Path(os.environ["CQE_CACHE"]) / "verdict").exists() and
                         any((Path(os.environ["CQE_CACHE"]) / "verdict").iterdir()))


class EndToEnd(unittest.TestCase):
    """One real `cqcheck user` run (example 01's reference, light) and its replay: exit status, stdout and stderr
    byte-identical, the second from the cache."""

    def test_replay(self):
        d = ROOT / "spec" / "examples" / "01_add_classical_const"
        with tempfile.TemporaryDirectory(prefix="cq-verdict-e2e-") as t:
            low = Path(t) / "m.ll"
            low.write_text((d / "add_classical_const.lowered.ll").read_text())
            env = dict(os.environ, CQE_CACHE=str(Path(t) / "cache"), CQCHECK_JOBS="1")
            env.pop(V.OFF_ENV, None)
            cmd = [sys.executable, "-m", "cqcheck", "user", "--o1", str(d / "add_classical_const.O1.ll"),
                   "--lowered", str(low), "--entry", "add_classical", "--light"]
            a = subprocess.run(cmd, cwd=ROOT / "checker", env=env, capture_output=True)
            self.assertEqual(len(list((Path(t) / "cache" / "verdict").glob("*.json"))), 1, a.stdout + a.stderr)
            b = subprocess.run(cmd, cwd=ROOT / "checker", env=env, capture_output=True)
            self.assertEqual((a.returncode, a.stdout, a.stderr), (b.returncode, b.stdout, b.stderr))
            self.assertIn(b"PASS", b.stdout)


if __name__ == "__main__":
    unittest.main()
