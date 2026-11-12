"""The pause effect: silence is part of the interface."""

from __future__ import annotations

from rich.text import Text

from soul.document import Directive
from soul.effects.base import RenderContext
from soul.parse.directives import number_option


class PauseEffect:
    name = "pause"

    def play(
        self,
        lines: list[Text],
        ctx: RenderContext,
        directive: Directive,
    ) -> None:
        ctx.pause(number_option(directive, "duration", 0.8))
