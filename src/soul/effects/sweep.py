"""The sweep effect: one soft band of light travels across a line."""

from __future__ import annotations

from typing import ClassVar

from rich.text import Text

from soul.document import Directive
from soul.effects.base import RenderContext
from soul.effects.paint import frame_plan, gaussian_window, tint_line
from soul.parse.directives import colour_option, number_option


class SweepEffect:
    name: ClassVar[str] = "sweep"

    def play(
        self,
        lines: list[Text],
        ctx: RenderContext,
        directive: Directive,
    ) -> None:
        duration = number_option(
            directive, "duration", 0.9, minimum=0.0, exclusive_minimum=True
        )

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
            count = len(line.plain)
            sigma = max(1.5, count / 8.0)
            for step in range(frames):
                progress = step / max(1, frames - 1)
                center = -sigma + progress * (count + 2.0 * sigma)
                ctx.output.rewrite_line(
                    tint_line(
                        line,
                        ctx,
                        peak,
                        gaussian_window(count, center, sigma),
                    ),
                    erase=False,
                )
                ctx.pause(step_delay)
            ctx.output.rewrite_line(line, erase=False)
            ctx.output.newline()
