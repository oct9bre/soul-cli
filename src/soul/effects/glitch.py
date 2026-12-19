"""The glitch effect: corrupted characters flicker before snapping into focus."""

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

DEFAULT_GLITCH_CHARS = "!@#$%^&*()_+-=[]{}|;:,.<>?/░▒▓█"


def _glitched_line(
    line: Text,
    ctx: RenderContext,
    corruption_chance: float,
    glitch_chars: str,
    final_styles: list[Style],
    step: int,
) -> Text:
    characters: list[str] = []
    styles: list[Style] = []
    rng = random.Random(step * 31337)
    
    for index, character in enumerate(line.plain):
        if character.isspace() or cell_len(character) != 1:
            characters.append(character)
            styles.append(final_styles[index])
            continue

        char_rng = rng.random()
        if char_rng < corruption_chance:
            glitch_char = glitch_chars[rng.randint(0, len(glitch_chars) - 1)]
            characters.append(glitch_char)
            styles.append(dim_style(final_styles[index], ctx))
        else:
            characters.append(character)
            styles.append(final_styles[index])

    return styled_text("".join(characters), styles)


class GlitchEffect:
    name: ClassVar[str] = "glitch"

    def play(
        self,
        lines: list[Text],
        ctx: RenderContext,
        directive: Directive,
    ) -> None:
        duration = number_option(
            directive, "duration", 0.8, minimum=0.0, exclusive_minimum=True
        )
        intensity = number_option(
            directive, "intensity", 0.3, minimum=0.01
        )
        glitch_chars = directive.options.get("chars", DEFAULT_GLITCH_CHARS)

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
                # Corruption chance decays linearly from intensity down to 0.0
                progress = step / frames
                corruption_chance = intensity * (1.0 - progress)
                ctx.output.rewrite_line(
                    _glitched_line(line, ctx, corruption_chance, glitch_chars, final_styles, step),
                    erase=False,
                )
                ctx.pause(step_delay)
            ctx.output.rewrite_line(line, erase=False)
            ctx.output.newline()
