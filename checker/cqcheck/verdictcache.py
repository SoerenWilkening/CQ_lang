"""The verdict cache of `cqcheck user` (the test suites' §6 runs): a run whose every input is unchanged replays the
stored exit status, stdout and stderr byte for byte instead of checking again.

The key (`key`) is a sha256 over everything the verdict is a function of:
  - the subcommand's arguments as parsed, with --o1 and --lowered replaced by the bytes of those files (never their
    paths: the suites write mutants into fresh temporary directories; no output line names an input path);
  - every environment variable whose name starts with CQ (CQ_*, CQE_*, CQD_*, CQO_*, CQCHECK_*: K, the sampling
    modes, CQ_ROOTS_EXTRA, the evaluator's caps, CQCHECK_JOBS), except the cache locations and this cache's switch;
  - the checker: every file under checker/ (the Python sources, rt/, oracle/, native/), every file under bundle/
    (the injection bundle the C oracle links, bundle/host), the pass sources the C oracle's plugin compiles
    (oracle._pass_inputs), spec.lock and the spec files the checker reads (CQ.h, BACKEND_ABI.md, drivers.txt);
  - the toolchain: each LLVM tool's resolved path, size and mtime, and the python and host OS versions.

Stored: $CQE_CACHE/verdict/<key>.json (cachegc prunes it like every other cache directory). Stored only for exit 0, 1
and 3 (a verdict); never 2 (an internal error, possibly transient), never a run killed by a signal or timeout (nothing
is written then), and never a run in which a lowered sample ended by timeout or a runner crash (run.run_samples sets
UNCACHEABLE; the C oracle's hang guard raises, an exit 2). CQCHECK_NO_VERDICT_CACHE=1 disables reading and writing;
`cqcheck selftest` sets it.
"""
from __future__ import annotations

import hashlib
import json
import os
import platform
import sys
import tempfile
from pathlib import Path
from typing import Callable, List, Optional

OFF_ENV = "CQCHECK_NO_VERDICT_CACHE"
VERSION = "verdict-1"
REPO = Path(__file__).resolve().parents[2]
# environment variables that only say where caches live or switch this cache: no verdict depends on them
_ENV_IGNORED = {OFF_ENV, "CQE_CACHE", "CQ_SAMPLES_CACHE", "CQ_TOOL_CACHE", "CQCHECK_CACHE_DAYS", "CQ_TEST_FULL",
                "CQ_TEST_LIGHT"}   # the test switches: cli.cmd_user turns them into the parsed light flag and CQ_QUICK
_LLVM_TOOLS = ("clang", "clang++", "opt", "llvm-link", "llvm-as", "llvm-config", "llvm-nm", "llc")

UNCACHEABLE: List[str] = []   # why this process's verdict must not be stored (a timeout, a runner crash)


def enabled() -> bool:
    return os.environ.get(OFF_ENV, "") in ("", "0")


def _tree(h, d: Path) -> None:
    for p in sorted(d.rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts and p.suffix != ".pyc":
            h.update(str(p.relative_to(REPO)).encode() + b"\0" + p.read_bytes() + b"\0")


def checker_digest() -> str:
    from cqcheck import oracle
    h = hashlib.sha256(VERSION.encode())
    _tree(h, REPO / "checker")
    _tree(h, REPO / "bundle")
    for p in oracle._pass_inputs():
        h.update(str(p).encode() + b"\0" + p.read_bytes() + b"\0")
    spec = Path(os.environ.get("CQ_SPEC_DIR", REPO / "spec"))
    for p in (REPO / "spec.lock", spec / "CQ.h", spec / "BACKEND_ABI.md", spec / "_tools" / "drivers.txt"):
        h.update(str(p).encode() + b"\0" + (p.read_bytes() if p.is_file() else b"<none>") + b"\0")
    llvm = Path(os.environ.get("CQ_LLVM_BIN", "/usr/local/opt/llvm@19/bin"))
    for t in _LLVM_TOOLS:
        p = llvm / t
        try:
            st = p.stat()
            h.update(f"{p.resolve()}\0{st.st_size}\0{st.st_mtime_ns}\0".encode())
        except OSError:
            h.update(f"{p}\0<none>\0".encode())
    h.update(f"{sys.version}\0{platform.platform()}\0{platform.mac_ver()[0]}\0".encode())
    return h.hexdigest()


def key(cmd: str, args: dict, files: dict) -> str:
    """`args`: the parsed arguments (JSON-able); `files`: argument name -> path, hashed by content."""
    h = hashlib.sha256()
    env = {k: v for k, v in os.environ.items() if k.startswith("CQ") and k not in _ENV_IGNORED}
    h.update(json.dumps([cmd, args, env, checker_digest()], sort_keys=True).encode())
    for name in sorted(files):
        h.update(name.encode() + b"\0" + Path(files[name]).read_bytes() + b"\0")
    return h.hexdigest()[:40]


def _path(k: str) -> Path:
    from cqcheck import run
    return run._cache_root() / "verdict" / f"{k}.json"


def _emit(out: str, err: str) -> None:
    for f, t in ((sys.stdout, out), (sys.stderr, err)):
        f.flush()
        f.buffer.write(t.encode("latin-1"))
        f.buffer.flush()


def _replay(d: dict) -> int:
    _emit(d["out"], d["err"])
    return int(d["rc"])


def cached(cmd: str, args: dict, files: dict, run: Callable[[], int]) -> int:
    """run() under the verdict cache: a stored verdict replayed, else run() with fds 1 and 2 captured, stored when
    cacheable, and its output passed on."""
    if not enabled():
        return run()
    try:
        k = key(cmd, args, files)
    except OSError:
        return run()                       # an input that cannot be read: the check reports it, nothing stored
    p = _path(k)
    try:
        d = json.loads(p.read_text())
        from cqcheck import cachegc
        cachegc.used(p)
        return _replay(d)
    except (OSError, ValueError, KeyError):
        pass
    del UNCACHEABLE[:]
    with tempfile.TemporaryFile() as fo, tempfile.TemporaryFile() as fe:
        sys.stdout.flush()
        sys.stderr.flush()
        saved = os.dup(1), os.dup(2)
        os.dup2(fo.fileno(), 1)
        os.dup2(fe.fileno(), 2)
        try:
            rc = run()
        finally:
            sys.stdout.flush()
            sys.stderr.flush()
            os.dup2(saved[0], 1)
            os.dup2(saved[1], 2)
            os.close(saved[0])
            os.close(saved[1])
            fo.seek(0)
            fe.seek(0)
            d = {"rc": None, "out": fo.read().decode("latin-1"), "err": fe.read().decode("latin-1")}
            _emit(d["out"], d["err"])
    d["rc"] = rc
    if rc in (0, 1, 3) and not UNCACHEABLE:
        p.parent.mkdir(parents=True, exist_ok=True)
        tmp = p.with_name(f"{p.name}.{os.getpid()}.tmp")
        tmp.write_text(json.dumps(d))
        os.replace(tmp, p)
    return rc
