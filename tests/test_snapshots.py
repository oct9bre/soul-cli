from __future__ import annotations

import errno
import os
import pty
import subprocess
import sys
import tty
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = Path(__file__).parent / "fixtures"


def _run_cli_in_pty(*args: str, timeout: float = 15.0) -> tuple[str, str, int]:
    """Run Soul on a real pseudo-terminal so Rich emits colour sequences."""
    env = {
        key: value
        for key, value in os.environ.items()
        if key not in {"NO_COLOR", "FORCE_COLOR", "CLICOLOR", "CLICOLOR_FORCE"}
    }
    env["TERM"] = "xterm-256color"
    env["COLORTERM"] = "truecolor"
    env["PYTHONPATH"] = os.pathsep.join(
        part for part in (str(ROOT / "src"), env.get("PYTHONPATH", "")) if part
    )

    master, slave = pty.openpty()
    tty.setraw(slave)
    try:
        process = subprocess.Popen(
            [sys.executable, "-m", "soul", *args],
            stdin=subprocess.DEVNULL,
            stdout=slave,
            stderr=subprocess.PIPE,
            env=env,
            close_fds=True,
        )
    finally:
        os.close(slave)

    chunks: list[bytes] = []
    try:
        try:
            process.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
            pytest.fail(f"soul did not finish within {timeout}s")

        while True:
            try:
                data = os.read(master, 4096)
            except OSError as exc:
                if exc.errno == errno.EIO:
                    break
                raise
            if not data:
                break
            chunks.append(data)
    finally:
        os.close(master)

    stderr = process.stderr.read() if process.stderr is not None else b""
    if process.stderr is not None:
        process.stderr.close()
    return b"".join(chunks).decode("utf-8"), stderr.decode("utf-8"), process.returncode


def test_instant_fade_ansi_output(snapshot):
    stdout, stderr, code = _run_cli_in_pty(
        "--instant",
        "--width",
        "40",
        "--theme",
        "dark",
        str(FIXTURES / "fade.md"),
    )

    assert code == 0
    assert stderr == ""
    # Snapshot the escapes as visible text so the expected ANSI stays reviewable.
    visible = stdout.encode("unicode_escape").decode("ascii")
    assert visible == snapshot
