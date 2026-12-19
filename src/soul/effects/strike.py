"""The strike effect: a line appears, then is drawn through, left to right."""

from __future__ import annotations

from typing import ClassVar

from rich.style import Style
from rich.text import Text

from soul.document import Directive
from soul.effects.base import RenderContext
from soul.effects.paint import char_styles, frame_plan, styled_text
from soul.parse.directives import number_option

_STRIKE = Style(strike=True)


def _struck_line(plain: str, styles: list[Style], struck: int) -> Text:
    return styled_text(
        plain,
        [
            style + _STRIKE if index < struck else style
            for index, style in enumerate(styles)
        ],
    )


class StrikeEffect:
    name: ClassVar[str] = "strike"

    def play(
        self,
        lines: list[Text],
        ctx: RenderContext,
        directive: Directive,
    ) -> None:
        hold = number_option(directive, "hold", 0.6, minimum=0.0)
        duration = number_option(
            directive, "duration", 0.8, minimum=0.0, exclusive_minimum=True
        )

        if ctx.instant:
            ctx.print_static(lines)
            return

        frames, step_delay = frame_plan(duration, ctx.speed, ctx.fps)

        for line in lines:
            if not line.plain:
                ctx.output.write_line(line)
                continue

            final_styles = char_styles(line, ctx.output.console, ctx)
            count = len(line.plain)
            ctx.output.rewrite_line(line, erase=False)
            ctx.pause(hold)

            for step in range(frames):
                struck = round(count * (step + 1) / frames)
                ctx.output.rewrite_line(
                    _struck_line(line.plain, final_styles, struck),
                    erase=False,
                )
                ctx.pause(step_delay)

            ctx.output.newline()
