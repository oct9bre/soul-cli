"""Test doubles for the renderer: no real terminal, no real time."""

from __future__ import annotations

from io import StringIO

from rich.console import Console
from rich.text import Text

from soul.effects.base import RenderContext
from soul.output import Capabilities
from soul.parse import parse_markdown
from soul.runtime import play
from soul.theme import DARK, Theme


class FakeClock:
    def __init__(self) -> None:
        self.value = 0.0
        self.sleeps: list[float] = []

    def now(self) -> float:
        return self.value

    def sleep(self, seconds: float) -> None:
        self.sleeps.append(seconds)
        self.value += seconds


class RecordingOutput:
    """Captures committed lines and rewritten frames, in plain text."""

    def __init__(
        self,
        *,
        width: int = 60,
        instant: bool = False,
        color: bool = True,
        truecolor: bool = True,
        theme: Theme = DARK,
    ) -> None:
        self.capabilities = Capabilities(
            width=width,
            is_tty=True,
            color=color,
            truecolor=truecolor,
            instant=instant,
        )
        self.console = Console(
            theme=theme.rich_theme(),
            width=width,
            file=StringIO(),
            force_terminal=color,
            color_system="truecolor" if truecolor else "auto",
            no_color=not color,
            highlight=False,
        )
        self.lines: list[str] = []
        self.frames: list[str] = []
        self.styled_lines: list[Text] = []
        self.styled_frames: list[Text] = []
        self.erasures: list[bool] = []
        self._pending: str | None = None
        self.cursor_visible = True
        self.cursor_events: list[str] = []

    @property
    def width(self) -> int:
        return self.capabilities.width

    def write_line(self, text) -> None:  # type: ignore[no-untyped-def]
        if self._pending is not None:
            self.lines.append(self._pending)
            self._pending = None
        self.lines.append(text.plain)
        self.styled_lines.append(text)

    def rewrite_line(self, text, *, erase: bool = True) -> None:  # type: ignore[no-untyped-def]
        self.frames.append(text.plain)
        self.styled_frames.append(text)
        self.erasures.append(erase)
        self._pending = text.plain

    def write_text(self, text) -> None:  # type: ignore[no-untyped-def]
        self._pending = (self._pending or "") + text.plain
        self.frames.append(self._pending)

    def newline(self) -> None:
        self.lines.append(self._pending if self._pending is not None else "")
        self._pending = None

    def reset(self) -> None:
        self._pending = None

    def hide_cursor(self) -> None:
        self.cursor_visible = False
        self.cursor_events.append("hide")

    def show_cursor(self) -> None:
        self.cursor_visible = True
        self.cursor_events.append("show")


def make_context(
    output: RecordingOutput,
    clock: FakeClock,
    *,
    instant: bool | None = None,
    speed: float = 1.0,
    fps: int = 30,
    theme: Theme = DARK,
    warnings: list[str] | None = None,
) -> RenderContext:
    return RenderContext(
        output=output,
        theme=theme,
        clock=clock,
        instant=output.capabilities.instant if instant is None else instant,
        speed=speed,
        fps=fps,
        warn=(warnings.append if warnings is not None else (lambda _message: None)),
    )


def render(
    source: str,
    *,
    instant: bool = True,
    speed: float = 1.0,
    fps: int = 30,
    width: int = 60,
    color: bool = True,
    truecolor: bool = True,
    theme: Theme = DARK,
    warnings: list[str] | None = None,
) -> tuple[RecordingOutput, FakeClock, object]:
    document = parse_markdown(source)
    output = RecordingOutput(
        width=width,
        instant=instant,
        color=color,
        truecolor=truecolor,
        theme=theme,
    )
    clock = FakeClock()
    context = make_context(
        output,
        clock,
        instant=instant,
        speed=speed,
        fps=fps,
        theme=theme,
        warnings=warnings,
    )
    play(document, context)
    return output, clock, document
