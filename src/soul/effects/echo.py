"""The echo effect: a line repeats, each return fainter than the last."""

from __future__ import annotations

from typing import ClassVar

from rich.color import Color
from rich.style import Style
from rich.text import Text

from soul.document import Directive
from soul.effects.base import RenderContext
from soul.effects.paint import (
    blend,
    char_styles,
    fallback_color,
    styled_text,
)
from soul.parse.directives import integer_option, number_option


def _decayed_line(line: Text, ctx: RenderContext, strength: float) -> Text:
    fade_to = Color.parse(ctx.theme.fade_from)
    styles = char_styles(line, ctx.output.console, ctx)
    decayed: list[Style] = []
    for style in styles:
        target = style.color or fallback_color(ctx.output.console, ctx)
        faded = style + Style(color=blend(target, fade_to, 1.0 - strength))
        if strength < 1.0:
            faded = faded + Style(dim=True)
        decayed.append(faded)
    return styled_text(line.plain, decayed)


class EchoEffect:
    name: ClassVar[str] = "echo"

    def play(
        self,
        lines: list[Text],
        ctx: RenderContext,
        directive: Directive,
    ) -> None:
        times = min(12, integer_option(directive, "times", 2, minimum=1))
        gap = number_option(directive, "gap", 0.25, minimum=0.0)
        decay = number_option(directive, "decay", 0.5, minimum=0.0)

        if ctx.instant:
            ctx.print_static(lines)
            return

        for line in lines:
            ctx.output.write_line(line)
            if not line.plain:
                continue

            strength = 1.0
            for _ in range(times):
                if gap > 0:
                    ctx.pause(gap)
                strength *= decay
                ctx.output.write_line(_decayed_line(line, ctx, strength))
