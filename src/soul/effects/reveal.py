"""The reveal effect: masked text resolves into the real words."""

from __future__ import annotations

from typing import ClassVar

from rich.cells import cell_len
from rich.style import Style
from rich.text import Text

from soul.document import Directive
from soul.effects.base import RenderContext
from soul.effects.paint import char_styles, dim_style, frame_plan, styled_text
from soul.parse.directives import number_option


def _masked_line(
    line: Text,
    ctx: RenderContext,
    revealed: int,
    mask: str,
    final_styles: list[Style],
) -> Text:
    characters: list[str] = []
    styles: list[Style] = []
    for index, character in enumerate(line.plain):
        # Whitespace and wide/combining characters keep their cells so the
        # line never changes width while the mask dissolves.
        if index < revealed or character.isspace() or cell_len(character) != 1:
            characters.append(character)
            styles.append(final_styles[index])
        else:
            characters.append(mask[index % len(mask)])
            styles.append(dim_style(final_styles[index], ctx))
    return styled_text("".join(characters), styles)


class RevealEffect:
    name: ClassVar[str] = "reveal"

    def play(
        self,
        lines: list[Text],
        ctx: RenderContext,
        directive: Directive,
    ) -> None:
        duration = number_option(
            directive, "duration", 0.9, minimum=0.0, exclusive_minimum=True
        )
        mask = directive.options.get("mask", "░")

        if ctx.instant or not (ctx.capabilities.color and ctx.theme.color):
            ctx.print_static(lines)
            return

        frames, step_delay = frame_plan(duration, ctx.speed, ctx.fps)

        for line in lines:
            if not line.plain:
                ctx.output.write_line(line)
                continue
            final_styles = char_styles(line, ctx.output.console, ctx)
            for step in range(frames):
                revealed = round(len(line.plain) * step / frames)
                ctx.output.rewrite_line(
                    _masked_line(line, ctx, revealed, mask, final_styles),
                    erase=False,
                )
                ctx.pause(step_delay)
            ctx.output.rewrite_line(line, erase=False)
            ctx.output.newline()
