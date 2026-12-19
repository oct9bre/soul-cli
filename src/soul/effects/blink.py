"""The blink effect: a mark waiting in the dark, like a held breath."""

from __future__ import annotations

from typing import ClassVar

from rich.text import Text

from soul.document import Directive
from soul.effects.base import RenderContext
from soul.parse.directives import number_option

DEFAULT_MARK = "▌"


class BlinkEffect:
    name: ClassVar[str] = "blink"

    def play(
        self,
        lines: list[Text],
        ctx: RenderContext,
        directive: Directive,
    ) -> None:
        duration = number_option(
            directive, "duration", 1.0, minimum=0.0, exclusive_minimum=True
        )
        interval = number_option(directive, "interval", 0.4, minimum=0.05)
        mark = directive.options.get("mark", DEFAULT_MARK)

        if ctx.instant:
            return

        mark_text = Text(mark)
        blank = Text("")
        remaining = duration
        visible = True
        last_was_mark = False

        while remaining > 1e-9:
            step = min(interval, remaining)
            if visible:
                ctx.output.rewrite_line(mark_text, erase=False)
                last_was_mark = True
            else:
                ctx.output.rewrite_line(blank, erase=True)
                last_was_mark = False
            ctx.pause(step)
            remaining -= step
            visible = not visible

        # Leave no mark behind; the held line itself is consumed.
        if last_was_mark:
            ctx.output.rewrite_line(blank, erase=True)
        ctx.output.newline()
