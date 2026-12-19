"""The assemble effect: characters gather into place in scattered order."""

from __future__ import annotations

import random
from typing import ClassVar

from rich.cells import cell_len
from rich.style import Style
from rich.text import Text

from soul.document import Directive
from soul.effects.base import RenderContext
from soul.effects.paint import char_styles, dim_style, frame_plan, styled_text
from soul.parse.directives import integer_option, number_option

DEFAULT_GRAIN = "·"


class AssembleEffect:
    name: ClassVar[str] = "assemble"

    def play(
        self,
        lines: list[Text],
        ctx: RenderContext,
        directive: Directive,
    ) -> None:
        duration = number_option(
            directive, "duration", 1.0, minimum=0.0, exclusive_minimum=True
        )
        seed = integer_option(directive, "seed", 0, minimum=0)
        grain = directive.options.get("grain", DEFAULT_GRAIN)

        if ctx.instant:
            ctx.print_static(lines)
            return

        frames, step_delay = frame_plan(duration, ctx.speed, ctx.fps)

        for line_index, line in enumerate(lines):
            if not line.plain:
                ctx.output.write_line(line)
                continue

            plain = line.plain
            final_styles = char_styles(line, ctx.output.console, ctx)
            order = [
                index
                for index, character in enumerate(plain)
                if not character.isspace() and cell_len(character) == 1
            ]
            rng = random.Random(seed + line_index * 7919)
            rng.shuffle(order)
            ranks = {char_index: rank for rank, char_index in enumerate(order)}
            total = len(order)

            for step in range(frames):
                revealed = round(total * step / frames)
                characters: list[str] = []
                styles: list[Style] = []
                for index, character in enumerate(plain):
                    if character.isspace() or cell_len(character) != 1:
                        characters.append(character)
                        styles.append(final_styles[index])
                    elif ranks[index] < revealed:
                        characters.append(character)
                        styles.append(final_styles[index])
                    else:
                        characters.append(grain[index % len(grain)])
                        styles.append(dim_style(final_styles[index], ctx))
                ctx.output.rewrite_line(
                    styled_text("".join(characters), styles), erase=False
                )
                ctx.pause(step_delay)

            ctx.output.rewrite_line(line, erase=False)
            ctx.output.newline()
