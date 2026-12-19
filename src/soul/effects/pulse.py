"""The pulse effect: a line brightens once or more, then settles."""

from __future__ import annotations

import math
from typing import ClassVar

from rich.text import Text

from soul.document import Directive
from soul.effects.base import RenderContext
from soul.effects.paint import frame_plan, tint_line
from soul.parse.directives import colour_option, integer_option, number_option


class PulseEffect:
    name: ClassVar[str] = "pulse"

    def play(
        self,
        lines: list[Text],
        ctx: RenderContext,
        directive: Directive,
    ) -> None:
        duration = number_option(
            directive, "duration", 1.2, minimum=0.0, exclusive_minimum=True
        )
        beats = integer_option(directive, "beats", 1, minimum=1)

        if ctx.instant or not (ctx.capabilities.color and ctx.theme.color):
            ctx.print_static(lines)
            return

        peak = colour_option(directive, "colour", ctx.theme.highlight)
        assert peak is not None
        frames, step_delay = frame_plan(duration, ctx.speed, ctx.fps)

        for line in lines:
            if not line.plain:
                ctx.output.write_line(line)
                continue
            for step in range(frames):
                progress = step / frames
                # A raised cosine is the softest way to breathe: it starts and
                # ends at rest, with no sudden jump when the line settles.
                amount = 0.85 * (1.0 - math.cos(2.0 * math.pi * beats * progress)) / 2.0
                ctx.output.rewrite_line(
                    tint_line(line, ctx, peak, amount),
                    erase=False,
                )
                ctx.pause(step_delay)
            ctx.output.rewrite_line(line, erase=False)
            ctx.output.newline()
