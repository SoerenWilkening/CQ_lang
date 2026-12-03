"""Run a test command under the pass cache: `cqcached.py [--quick] [--plugin SO] [--dir D]... [--stat-dir D]...
-- <command...>`.

--quick: under ctest's light default (CQ_TEST_LIGHT=1, no CQ_TEST_FULL=1) the command runs with CQ_QUICK=1 (sampling's
quick sample counts and search budget).

A pass (exit 0) whose every input is unchanged replays the stored stdout and stderr instead of running again; a failure
is never stored, so a failing test always runs. Used for the checker's own tests (cq_add_python_unit_classes, the
chk-drivers corpus chunks), whose cost is the checker's sampling and builds over the spec corpus, and for the §6 suites'
per-entry tests (cq_add_unit_tests), whose replay is then one interpreter start instead of a lowering and a verdict replay.

The key (verdictcache's discipline): the command line and working directory; every CQ* environment variable (CQ_TEST_FULL
and CQ_TEST_LIGHT included) except the cache locations and the cache switch; verdictcache.checker_digest() (checker/,
bundle/, the pass sources the C oracle compiles, spec.lock, which pins every spec example file by sha256, CQ.h,
BACKEND_ABI.md, drivers.txt, the LLVM tools' identity, python and OS versions); every file under each --dir (the test's
own directory: the script and its fixtures), tests/cqtest.py, every file under pass/ and tools/; the path, size and
modification time of every file under each --stat-dir (tests/ and driver/ for the §6 suites, whose runners read probes
and helpers across tests/: a stat walk, 0.05 s, where hashing tests/ takes 0.3 s); and the bytes of --plugin when given
(the built cq-lower plugin a test runs). Stored under $CQE_CACHE/testpass. CQCHECK_NO_VERDICT_CACHE=1
disables it, as it does the verdict cache.
"""
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "checker"))
from cqcheck import run, verdictcache   # noqa: E402

_ENV_IGNORED = verdictcache._ENV_IGNORED - {"CQ_TEST_FULL", "CQ_TEST_LIGHT"}


def _stat_tree(h, d: Path) -> None:
    out = []
    for top, dirs, files in os.walk(d):   # os.walk: pathlib's per-file overhead was 0.2 s on tests/
        dirs[:] = [x for x in dirs if x != "__pycache__"]
        rel = os.path.relpath(top, ROOT)
        for f in files:
            st = os.stat(os.path.join(top, f))
            out.append(f"{rel}/{f}\0{st.st_size}\0{st.st_mtime_ns}\0")
    h.update("".join(sorted(out)).encode())


def key(cmd, dirs, plugin, stat_dirs=()) -> str:
    h = hashlib.sha256(b"testpass-1\0")
    env = {k: v for k, v in os.environ.items() if k.startswith("CQ") and k not in _ENV_IGNORED}
    h.update(json.dumps([cmd, os.getcwd(), env, verdictcache.checker_digest()], sort_keys=True).encode())
    for d in [Path(x) for x in dirs] + [ROOT / "pass", ROOT / "tools"]:
        verdictcache._tree(h, d.resolve())
    h.update((ROOT / "tests" / "cqtest.py").read_bytes())
    for d in stat_dirs:
        _stat_tree(h, Path(d).resolve())
    if plugin:
        h.update(Path(plugin).read_bytes())
    return h.hexdigest()[:40]


def main() -> int:
    argv = sys.argv[1:]
    cut = argv.index("--")
    opts, cmd = argv[:cut], argv[cut + 1:]
    dirs = [opts[i + 1] for i, o in enumerate(opts) if o == "--dir"]
    stat_dirs = [opts[i + 1] for i, o in enumerate(opts) if o == "--stat-dir"]
    if "--quick" in opts and os.environ.get("CQ_TEST_LIGHT") == "1" and os.environ.get("CQ_TEST_FULL") != "1":
        os.environ["CQ_QUICK"] = "1"
    plugin = next((opts[i + 1] for i, o in enumerate(opts) if o == "--plugin"), None)
    if not verdictcache.enabled():
        return subprocess.run(cmd).returncode
    p = run._cache_root() / "testpass" / f"{key(cmd, dirs, plugin, stat_dirs)}.json"
    try:
        d = json.loads(p.read_text())
        from cqcheck import cachegc
        cachegc.used(p)
        print(f"cqcached: a stored pass replayed ({p.name})", file=sys.stderr)
        return verdictcache._replay(d)
    except (OSError, ValueError, KeyError):
        pass
    r = subprocess.run(cmd, capture_output=True)
    d = {"rc": r.returncode, "out": r.stdout.decode("latin-1"), "err": r.stderr.decode("latin-1")}
    verdictcache._emit(d["out"], d["err"])
    if r.returncode == 0:
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_name(f"{p.name}.{os.getpid()}.tmp")
        tmp.write_text(json.dumps(d))
        os.replace(tmp, p)
    return r.returncode


if __name__ == "__main__":
    sys.exit(main())
