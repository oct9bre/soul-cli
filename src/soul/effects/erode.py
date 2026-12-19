"""The erode effect: a line holds, then dissolves into dust."""

from __future__ import annotations

import random
from typing import ClassVar

from rich.cells import cell_len
from rich.style import Style
from rich.text import Text

from soul.document import Directive
from soul.effects.base import RenderContext
from soul.effects.paint import char_styles, dim_style, frame_plan, styled_text
from soul.parse.directives import number_option

DEFAULT_GRAIN = "·"


def _grain_cells(character: str, grain: str, offset: int) -> str:
    width = max(1, cell_len(character))
    return "".join(grain[(offset + index) % len(grain)] for index in range(width))


def _eroded_line(
    line: Text,
    ctx: RenderContext,
    progress: float,
    thresholds: list[float],
    grain: str,
    final_styles: list[Style],
) -> Text:
    characters: list[str] = []
    styles: list[Style] = []

    for index, character in enumerate(line.plain):
        # Whitespace, combining marks and wide characters keep their shape so
        # the line's width stays stable while the dust settles.
        width = cell_len(character)
        if character.isspace() or width != 1:
            characters.append(character)
            styles.append(final_styles[index])
            continue

        threshold = thresholds[index]
        if progress >= threshold:
            characters.append(" ")
            styles.append(final_styles[index])
        elif progress >= threshold * 0.5:
            characters.append(_grain_cells(character, grain, index))
            styles.append(dim_style(final_styles[index], ctx))
        else:
            characters.append(character)
            styles.append(final_styles[index])

    return styled_text("".join(characters), styles)


class ErodeEffect:
    name: ClassVar[str] = "erode"

    def play(
        self,
        lines: list[Text],
        ctx: RenderContext,
        directive: Directive,
    ) -> None:
        duration = number_option(
            directive, "duration", 1.2, minimum=0.0, exclusive_minimum=True
        )
        hold = number_option(directive, "hold", 0.5, minimum=0.0)
        grain = directive.options.get("grain", DEFAULT_GRAIN)

        if ctx.instant:
            ctx.print_static(lines)
            return

        frames, step_delay = frame_plan(duration, ctx.speed, ctx.fps)

        for line_index, line in enumerate(lines):
            if not line.plain:
                ctx.output.write_line(line)
                continue

            final_styles = char_styles(line, ctx.output.console, ctx)
            rng = random.Random(31337 + line_index * 1009)
            thresholds = [
                0.15 + 0.85 * rng.random() if not character.isspace() else 2.0
                for character in line.plain
            ]

            ctx.output.rewrite_line(line, erase=False)
            ctx.pause(hold)

            for step in range(frames):
                progress = (step + 1) / frames
                ctx.output.rewrite_line(
                    _eroded_line(line, ctx, progress, thresholds, grain, final_styles),
                    erase=False,
                )
                ctx.pause(step_delay)

            ctx.output.rewrite_line(
                _eroded_line(line, ctx, 1.0, thresholds, grain, final_styles),
                erase=False,
            )
            ctx.output.newline()
