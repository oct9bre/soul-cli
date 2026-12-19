"""The typewriter effect: words arrive one character at a time."""

from __future__ import annotations

from typing import ClassVar

from rich.text import Text

from soul.document import Directive
from soul.effects.base import RenderContext
from soul.parse.directives import number_option

_STRONG_PAUSE = ".!?"
_SOFT_PAUSE = ",;:"


class TypeWriterEffect:
    name: ClassVar[str] = "type"

    def play(
        self,
        lines: list[Text],
        ctx: RenderContext,
        directive: Directive,
    ) -> None:
        if ctx.instant:
            ctx.print_static(lines)
            return

        cps = number_option(directive, "cps", 28.0, minimum=0.0, exclusive_minimum=True)
        linger = number_option(directive, "linger", 3.0, minimum=1.0)
        delay = 1.0 / cps

        for line in lines:
            plain = line.plain
            if not plain:
                ctx.output.write_line(line)
                continue
            for count in range(1, len(plain) + 1):
                # Append one character. Redrawing the whole line per keystroke
                # repaints it dozens of times a second, which reads as a blink.
                ctx.output.write_text(line[count - 1 : count])
                character = plain[count - 1]
                if character in _STRONG_PAUSE:
                    ctx.pause(delay * linger)
                elif character in _SOFT_PAUSE:
                    ctx.pause(delay * (1.0 + (linger - 1.0) / 2.0))
                else:
                    ctx.pause(delay)
            ctx.output.newline()
