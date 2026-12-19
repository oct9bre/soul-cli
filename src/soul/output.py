"""Terminal output: the only place that writes to the screen.

Effects never touch streams directly. They call `write_line` (commit a finished
line), `write_text` (append to the current line), or `rewrite_line` (repaint the
current line). That distinction is what keeps the renderer scroll-preserving and
testable.
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Protocol, TextIO

from rich.console import Console
from rich.text import Text


class SoulConsole(Console):
    """A Console that lets the CLI decide what a broken pipe means.

    Rich's default `on_broken_pipe` exits with status 1 from inside
    `Console.print`, bypassing the command's own interrupt/pipe handling. Soul
    treats a closed pipe as a successful early exit, so surface the error and
    let the CLI silence stdout and exit 0.
    """

    def on_broken_pipe(self) -> None:
        self.quiet = True
        raise BrokenPipeError


@dataclass(frozen=True)
class Capabilities:
    width: int
    is_tty: bool
    color: bool
    truecolor: bool
    instant: bool


class Output(Protocol):
    @property
    def width(self) -> int: ...
    @property
    def console(self) -> Console: ...
    @property
    def capabilities(self) -> Capabilities: ...

    def write_line(self, text: Text) -> None: ...
    def write_text(self, text: Text) -> None: ...
    def rewrite_line(self, text: Text, *, erase: bool = True) -> None: ...
    def hide_cursor(self) -> None: ...
    def show_cursor(self) -> None: ...
    def newline(self) -> None: ...
    def reset(self) -> None: ...


def _isatty(stream: object) -> bool:
    isatty = getattr(stream, "isatty", None)
    if not callable(isatty):
        return False
    try:
        return bool(isatty())
    except Exception:
        return False


def detect_capabilities(
    console: Console,
    stream: object,
    *,
    forced_instant: bool | None = None,
    env: Mapping[str, str] | None = None,
) -> Capabilities:
    """Decide how much the terminal can do, and whether to animate at all."""
    env = os.environ if env is None else env
    is_tty = _isatty(stream)
    env_allows_color = "NO_COLOR" not in env and env.get("TERM", "") != "dumb"
    color = is_tty and env_allows_color
    truecolor = color and console.color_system == "truecolor"
    instant = (
        forced_instant
        if forced_instant is not None
        else (not is_tty or not color)
    )
    return Capabilities(
        width=console.width,
        is_tty=is_tty,
        color=color,
        truecolor=truecolor,
        instant=instant,
    )


class TerminalOutput:
    """Writes pre-wrapped lines to a terminal, with careful redraw support."""

    def __init__(
        self,
        console: Console,
        stream: TextIO,
        capabilities: Capabilities,
        *,
        emit_control: bool,
    ) -> None:
        self.console = console
        self.stream = stream
        self.capabilities = capabilities
        self.emit_control = emit_control

    @property
    def width(self) -> int:
        return self.console.width

    def write_line(self, text: Text) -> None:
        self.console.print(text, end="\n", soft_wrap=True, highlight=False)

    def write_text(self, text: Text) -> None:
        """Append text at the cursor without returning to line start.

        This is the typewriter's primitive: because nothing is erased, the
        terminal never repaints a partial line, so there is nothing to blink
        or flash at high character rates.
        """
        self.console.print(text, end="", soft_wrap=True, highlight=False)
        self.stream.flush()

    def rewrite_line(self, text: Text, *, erase: bool = True) -> None:
        """Redraw the current line in a single write.

        Erasing and flushing before drawing makes the terminal paint a blank
        line first, which reads as a flash at low frame rates. The erase and the
        new content are flushed together. Effects that keep the text length
        constant (a colour fade) can skip the erase entirely.
        """
        if not self.emit_control:
            self.write_line(text)
            return
        prefix = "\r\x1b[2K" if erase else "\r"
        self.stream.write(prefix)
        self.console.print(text, end="", soft_wrap=True, highlight=False)
        self.stream.flush()

    def newline(self) -> None:
        self.stream.write("\n")
        self.stream.flush()

    def hide_cursor(self) -> None:
        """Hide the cursor while text is being redrawn in place."""
        if not (self.capabilities.is_tty and self.emit_control):
            return
        try:
            self.stream.write("\x1b[?25l")
            self.stream.flush()
        except Exception:
            # Cursor cosmetics must never break a render.
            pass

    def show_cursor(self) -> None:
        """Restore the cursor. Safe to call more than once."""
        if not self.capabilities.is_tty:
            return
        try:
            self.stream.write("\x1b[?25h")
            self.stream.flush()
        except Exception:
            pass

    def reset(self) -> None:
        """Leave the cursor at a clean line start after an interrupt."""
        self.stream.write("\n")
        self.stream.flush()
