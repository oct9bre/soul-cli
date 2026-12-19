from __future__ import annotations

from io import StringIO

import pytest
from rich.console import Console

from soul.output import Capabilities, TerminalOutput, detect_capabilities
from soul.theme import DARK


class FakeStream:
    def __init__(self, tty: bool) -> None:
        self._tty = tty
        self.value = ""

    def isatty(self) -> bool:
        return self._tty

    def write(self, value: str) -> None:
        self.value += value

    def flush(self) -> None:
        pass


def _console(stream, *, tty: bool, width: int = 50) -> Console:
    return Console(
        file=stream,
        force_terminal=tty,
        color_system="truecolor" if tty else None,
        width=width,
        theme=DARK.rich_theme(),
    )


def test_detects_a_tty_with_colour():
    stream = FakeStream(tty=True)
    capabilities = detect_capabilities(_console(stream, tty=True), stream, env={})
    assert capabilities.is_tty
    assert capabilities.color
    assert capabilities.truecolor
    assert not capabilities.instant


def test_non_tty_forces_static_mode():
    stream = FakeStream(tty=False)
    capabilities = detect_capabilities(_console(stream, tty=False), stream, env={})
    assert not capabilities.is_tty
    assert not capabilities.color
    assert capabilities.instant


def test_no_color_forces_static_mode():
    stream = FakeStream(tty=True)
    capabilities = detect_capabilities(
        _console(stream, tty=True), stream, env={"NO_COLOR": "1"}
    )
    assert capabilities.instant


def test_dumb_terminal_forces_static_mode():
    stream = FakeStream(tty=True)
    capabilities = detect_capabilities(
        _console(stream, tty=True), stream, env={"TERM": "dumb"}
    )
    assert capabilities.instant


def test_explicit_animate_overrides_detection():
    stream = FakeStream(tty=False)
    capabilities = detect_capabilities(
        _console(stream, tty=False), stream, forced_instant=False, env={}
    )
    assert not capabilities.instant
    assert capabilities.color is False


def test_rewrite_without_control_falls_back_to_a_line():
    stream = FakeStream(tty=False)
    console = _console(stream, tty=False)
    capabilities = Capabilities(50, False, False, False, True)
    output = TerminalOutput(console, stream, capabilities, emit_control=False)

    output.rewrite_line(console.render_str("hello"))

    assert "hello" in stream.value
    assert "\r" not in stream.value
    assert "\x1b[2K" not in stream.value


def test_rewrite_with_control_erases_the_line():
    stream = FakeStream(tty=True)
    console = _console(stream, tty=True)
    capabilities = Capabilities(50, True, True, True, False)
    output = TerminalOutput(console, stream, capabilities, emit_control=True)

    output.rewrite_line(console.render_str("hello"))

    assert "\r\x1b[2K" in stream.value
    assert "hello" in stream.value


def test_rewrite_without_erase_only_returns_the_cursor():
    stream = FakeStream(tty=True)
    console = _console(stream, tty=True)
    capabilities = Capabilities(50, True, True, True, False)
    output = TerminalOutput(console, stream, capabilities, emit_control=True)

    output.rewrite_line(console.render_str("hello"), erase=False)

    assert stream.value.startswith("\r")
    assert "\x1b[2K" not in stream.value
    assert "hello" in stream.value


def test_write_text_appends_without_returning_or_erasing():
    stream = FakeStream(tty=True)
    console = _console(stream, tty=True)
    capabilities = Capabilities(50, True, True, True, False)
    output = TerminalOutput(console, stream, capabilities, emit_control=True)

    output.write_text(console.render_str("a"))
    output.write_text(console.render_str("b"))

    assert stream.value == "ab"
    assert "\r" not in stream.value
    assert "\x1b[2K" not in stream.value


def test_cursor_is_hidden_and_shown_on_a_tty():
    stream = FakeStream(tty=True)
    console = _console(stream, tty=True)
    capabilities = Capabilities(50, True, True, True, False)
    output = TerminalOutput(console, stream, capabilities, emit_control=True)

    output.hide_cursor()
    output.show_cursor()

    assert "\x1b[?25l" in stream.value
    assert "\x1b[?25h" in stream.value


def test_cursor_control_is_never_emitted_off_a_tty():
    stream = FakeStream(tty=False)
    console = _console(stream, tty=False)
    capabilities = Capabilities(50, False, False, False, True)
    output = TerminalOutput(console, stream, capabilities, emit_control=False)

    output.hide_cursor()
    output.show_cursor()

    assert stream.value == ""


def test_console_broken_pipe_is_raised_not_exited():
    from soul.output import SoulConsole

    console = SoulConsole(file=StringIO())

    def fail() -> None:
        raise BrokenPipeError

    console._write_buffer = fail  # type: ignore[method-assign]
    with pytest.raises(BrokenPipeError):
        console._check_buffer()
    assert console.quiet
