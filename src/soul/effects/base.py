"""Effect protocol and the context an effect is allowed to touch."""

from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import ClassVar, Protocol

from rich.text import Text

from soul.document import Directive
from soul.output import Output
from soul.theme import Theme


class Clock(Protocol):
    def now(self) -> float: ...
    def sleep(self, seconds: float) -> None: ...


class RealClock:
    def now(self) -> float:
        return time.perf_counter()

    def sleep(self, seconds: float) -> None:
        if seconds > 0:
            time.sleep(seconds)


def _noop_warn(message: str) -> None:
    return None


@dataclass
class RenderContext:
    output: Output
    theme: Theme
    clock: Clock
    instant: bool
    speed: float
    fps: int
    warn: Callable[[str], None] = field(default=_noop_warn)

    @property
    def capabilities(self):  # type: ignore[no-untyped-def]
        return self.output.capabilities

    def pause(self, seconds: float) -> None:
        if self.instant or seconds <= 0:
            return
        self.clock.sleep(seconds / self.speed)

    def print_static(self, lines: list[Text]) -> None:
        for line in lines:
            self.output.write_line(line)


class Effect(Protocol):
    name: ClassVar[str]

    def play(
        self,
        lines: list[Text],
        ctx: RenderContext,
        directive: Directive,
    ) -> None: ...
