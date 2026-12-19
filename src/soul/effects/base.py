"""Effect protocol and the context an effect is allowed to touch."""

from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass, field
from typing import ClassVar, Protocol

from rich.text import Text

from soul.document import Directive
from soul.output import Capabilities, Output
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


# A gap larger than this between the previous frame target and now means the
# playback paused for something other than rendering (or stalled). Re-anchor the
# deadline instead of letting that gap eat the next delay.
_PACING_GAP_LIMIT = 0.1


@dataclass
class RenderContext:
    output: Output
    theme: Theme
    clock: Clock
    instant: bool
    speed: float
    fps: int
    warn: Callable[[str], None] = field(default=_noop_warn)
    _deadline: float | None = field(default=None, init=False, repr=False)

    @property
    def capabilities(self) -> Capabilities:
        return self.output.capabilities

    def pause(self, seconds: float) -> None:
        """Hold for `seconds`, compensating for work already spent drawing.

        Delays form an absolute schedule rather than a series of relative
        `sleep()` calls, so rendering time between frames and the timer
        overshoot of one sleep do not accumulate as drift over a long effect.
        """
        if self.instant or seconds <= 0:
            return
        duration = seconds / self.speed
        now = self.clock.now()
        if self._deadline is None or now - self._deadline > _PACING_GAP_LIMIT:
            self._deadline = now
        self._deadline += duration
        delay = self._deadline - now
        if delay <= 0:
            # The frame itself took longer than the planned delay. Skip the
            # sleep and start the next gap from now rather than bursting to
            # catch up.
            self._deadline = now
            return
        self.clock.sleep(delay)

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
