from __future__ import annotations

from pathlib import Path

import pytest
from typer.testing import CliRunner

import soul.cli as cli

FIXTURES = Path(__file__).parent / "fixtures"
EXPECTED = FIXTURES / "expected" / "letter.txt"


def invoke(*args: str, input: str | None = None):
    return CliRunner().invoke(cli.app, list(args), input=input)


def test_version_is_printed():
    from soul import __version__

    result = invoke("--version")
    assert result.exit_code == 0
    assert result.stdout.strip() == f"soul {__version__}"


def test_instant_output_matches_golden():
    result = invoke("--instant", "--width", "50", str(FIXTURES / "letter.md"))
    assert result.exit_code == 0
    assert result.stdout == EXPECTED.read_text(encoding="utf-8")


def test_non_tty_defaults_to_static_output():
    result = invoke("--width", "50", str(FIXTURES / "letter.md"))
    assert result.exit_code == 0
    assert "\x1b" not in result.stdout
    assert result.stdout == EXPECTED.read_text(encoding="utf-8")


def test_missing_file_is_a_runtime_error():
    result = invoke("nope.md")
    assert result.exit_code == 1
    assert result.stdout == ""
    assert "nope.md" in result.stderr
    assert "no such file" in result.stderr


def test_directory_is_a_clear_error():
    result = invoke(str(FIXTURES))
    assert result.exit_code == 1
    assert "is a directory" in result.stderr


def test_unknown_theme_is_a_usage_error():
    result = invoke("--theme", "neon", str(FIXTURES / "letter.md"))
    assert result.exit_code == 2
    assert "unknown theme" in result.stderr


def test_out_of_range_speed_is_a_usage_error():
    result = invoke("--speed", "0", str(FIXTURES / "letter.md"))
    assert result.exit_code == 2


def test_unknown_option_is_a_usage_error():
    result = invoke("--wat", str(FIXTURES / "letter.md"))
    assert result.exit_code == 2
    assert "No such option" in result.stderr


def test_unknown_directive_warns_but_renders(tmp_path):
    source = tmp_path / "unknown.md"
    source.write_text("::: sparkle\nhello\n:::\n", encoding="utf-8")

    result = invoke("--instant", str(source))

    assert result.exit_code == 0
    assert "sparkle" in result.stderr
    assert "hello" in result.stdout


def test_stdin_is_supported():
    result = invoke("--instant", "-", input="# Hello from stdin\n")
    assert result.exit_code == 0
    assert "Hello from stdin" in result.stdout


def test_invalid_utf8_is_a_clear_error(tmp_path):
    source = tmp_path / "bad.md"
    source.write_bytes(b"\xff\xfe\xfa")
    result = invoke(str(source))
    assert result.exit_code == 1
    assert "not valid UTF-8" in result.stderr


def test_broken_pipe_exits_cleanly(monkeypatch, tmp_path):
    def explode(document, context):
        raise BrokenPipeError

    monkeypatch.setattr(cli, "play", explode)
    monkeypatch.setattr(cli, "_silence_broken_pipe", lambda: None)

    result = invoke("--instant", str(FIXTURES / "letter.md"))

    assert result.exit_code == 0
    assert "Traceback" not in (result.stdout + result.stderr)


def test_help_is_available():
    result = invoke("--help")
    assert result.exit_code == 0
    assert "Usage:" in result.stdout


def test_missing_argument_is_a_usage_error():
    result = invoke()
    assert result.exit_code == 2
    assert "--help" in result.stderr


def test_empty_file_renders_nothing():
    result = invoke("--instant", "-", input="")
    assert result.exit_code == 0
    assert result.stdout == ""


def test_unreadable_file_is_a_runtime_error(tmp_path):
    import os

    if os.geteuid() == 0:
        pytest.skip("permissions are not enforced for root")

    locked = tmp_path / "locked.md"
    locked.write_text("secret\n", encoding="utf-8")
    locked.chmod(0)
    try:
        result = invoke("--instant", str(locked))
    finally:
        locked.chmod(0o600)

    assert result.exit_code == 1
    assert "permission denied" in result.stderr


def test_mono_theme_runs():
    result = invoke("--instant", "--theme", "mono", "--width", "50", str(FIXTURES / "letter.md"))
    assert result.exit_code == 0
    assert "The porch light stayed on." in result.stdout


def test_animate_forces_frames_even_when_piped(monkeypatch):
    seen = {}
    real_play = cli.play

    def spy(document, context):
        seen["instant"] = context.instant
        return real_play(document, context)

    monkeypatch.setattr(cli, "play", spy)
    result = invoke("--animate", "--width", "50", str(FIXTURES / "letter.md"))

    assert result.exit_code == 0
    assert seen["instant"] is False
    assert "The porch light stayed on." in result.stdout
    # No colour means the fade is static and the typewriter appends, so a piped
    # stream stays free of redraw sequences even when animation is forced.
    assert "\r\x1b[2K" not in result.stdout


def test_double_dash_stops_option_parsing():
    result = invoke("--instant", "--", "--missing.md")
    assert result.exit_code == 1
    assert "no such file" in result.stderr


def test_permission_error_is_clear(monkeypatch):
    def deny(file):
        raise PermissionError

    monkeypatch.setattr(cli, "_read_source", deny)
    result = invoke("--instant", str(FIXTURES / "letter.md"))
    assert result.exit_code == 1
    assert "permission denied" in result.stderr


def test_unexpected_os_error_is_clear(monkeypatch):
    def fail(file):
        raise OSError("boom")

    monkeypatch.setattr(cli, "_read_source", fail)
    result = invoke("--instant", str(FIXTURES / "letter.md"))
    assert result.exit_code == 1
    assert "boom" in result.stderr


def test_interrupt_exits_130_without_a_traceback(monkeypatch):
    def interrupt(document, context):
        raise KeyboardInterrupt

    monkeypatch.setattr(cli, "play", interrupt)

    result = invoke("--instant", str(FIXTURES / "letter.md"))

    assert result.exit_code == 130
    assert "Traceback" not in (result.stdout + result.stderr)
