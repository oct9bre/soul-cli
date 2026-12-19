"""The flash effect: one or more hard reversals, then settle."""

from __future__ import annotations

from typing import ClassVar

from rich.style import Style
from rich.text import Text

from soul.document import Directive
from soul.effects.base import RenderContext
from soul.effects.paint import char_styles, styled_text
from soul.parse.directives import integer_option, number_option

_REVERSE = Style(reverse=True)


def _reversed_line(line: Text, ctx: RenderContext) -> Text:
    styles = char_styles(line, ctx.output.console, ctx)
    return styled_text(line.plain, [style + _REVERSE for style in styles])


class FlashEffect:
    name: ClassVar[str] = "flash"

    def play(
        self,
        lines: list[Text],
        ctx: RenderContext,
        directive: Directive,
    ) -> None:
        times = min(12, integer_option(directive, "times", 1, minimum=1))
        interval = number_option(directive, "interval", 0.16, minimum=0.01)

        if ctx.instant or not (ctx.capabilities.color and ctx.theme.color):
            ctx.print_static(lines)
            return

        half = interval / 2.0

        for line in lines:
            if not line.plain:
                ctx.output.write_line(line)
                continue

            reversed_line = _reversed_line(line, ctx)
            for _ in range(times):
                ctx.output.rewrite_line(reversed_line, erase=False)
                ctx.pause(half)
                ctx.output.rewrite_line(line, erase=False)
                ctx.pause(half)
            ctx.output.newline()
