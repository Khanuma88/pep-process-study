"""Thin wrappers around the git command line, always bound to the pinned commit."""

import os
import re
import subprocess
from collections.abc import Iterator
from pathlib import Path

from pepstudy.config import CLONE_DIR, PINNED_COMMIT, REPO_URL

# Ignore the user's global and system git configuration so results never depend on it.
_ENV = {**os.environ, "GIT_CONFIG_GLOBAL": os.devnull, "GIT_CONFIG_NOSYSTEM": "1"}
_PEP_PATH = re.compile(r"^peps/pep-(\d{4})\.rst$")


def _git(*args: str, cwd: Path | None = None) -> subprocess.CompletedProcess[bytes]:
    return subprocess.run(
        ["git", *args],
        cwd=cwd,
        env=_ENV,
        capture_output=True,
        check=True,
    )


def fetch() -> None:
    """Clone the studied repository into the project directory and verify the pinned commit."""
    if not (CLONE_DIR / ".git").exists() and not (CLONE_DIR / "HEAD").exists():
        CLONE_DIR.parent.mkdir(parents=True, exist_ok=True)
        # --no-checkout: files are read straight from the pinned commit, never from a working tree.
        _git("clone", "--quiet", "--no-checkout", REPO_URL, str(CLONE_DIR))
    _git("-C", str(CLONE_DIR), "cat-file", "-e", f"{PINNED_COMMIT}^{{commit}}")


def run(*args: str) -> str:
    """Run a git command inside the clone and return its standard output as text."""
    out = _git("-C", str(CLONE_DIR), *args).stdout
    return out.decode("utf-8", errors="replace")


def pep_paths() -> dict[int, str]:
    """Return PEP number -> file path for every PEP file at the pinned commit."""
    listing = run("ls-tree", "-r", "--name-only", PINNED_COMMIT, "peps/")
    found: dict[int, str] = {}
    for path in listing.splitlines():
        match = _PEP_PATH.match(path)
        if match:
            found[int(match.group(1))] = path
    return found


def read_files(paths: list[str]) -> dict[str, str]:
    """Read files exactly as they are in the pinned commit, using one `git cat-file --batch`."""
    request = "".join(f"{PINNED_COMMIT}:{p}\n" for p in paths).encode()
    proc = subprocess.run(
        ["git", "-C", str(CLONE_DIR), "cat-file", "--batch"],
        input=request,
        env=_ENV,
        capture_output=True,
        check=True,
    )
    data = proc.stdout
    result: dict[str, str] = {}
    pos = 0
    for path in paths:
        end = data.index(b"\n", pos)
        _sha, kind, size = data[pos:end].decode().split()
        if kind != "blob":
            msg = f"{path} is not a file at the pinned commit"
            raise RuntimeError(msg)
        start = end + 1
        result[path] = data[start : start + int(size)].decode("utf-8", errors="replace")
        pos = start + int(size) + 1
    return result


def stream_log(*args: str) -> Iterator[str]:
    """Stream the output of `git log` lines; the history is always limited to the pinned commit."""
    with subprocess.Popen(
        ["git", "-C", str(CLONE_DIR), "log", PINNED_COMMIT, *args],
        env=_ENV,
        stdout=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        errors="replace",
    ) as proc:
        assert proc.stdout is not None  # noqa: S101 - guaranteed by stdout=PIPE
        yield from proc.stdout
        if proc.wait() != 0:
            msg = "git log failed"
            raise RuntimeError(msg)
