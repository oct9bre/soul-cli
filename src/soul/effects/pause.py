"""The pause effect: silence is part of the interface."""

from __future__ import annotations

from typing import ClassVar

from rich.text import Text

from soul.document import Directive
from soul.effects.base import RenderContext
from soul.parse.directives import number_option


class PauseEffect:
    name: ClassVar[str] = "pause"

    def play(
        self,
        lines: list[Text],
        ctx: RenderContext,
        directive: Directive,
    ) -> None:
        ctx.pause(number_option(directive, "duration", 0.8))
