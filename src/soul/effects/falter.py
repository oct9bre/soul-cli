"""The falter effect: a nervous typewriter that hesitates and hangs."""

from __future__ import annotations

import random
from typing import ClassVar

from rich.text import Text

from soul.document import Directive
from soul.effects.base import RenderContext
from soul.parse.directives import integer_option, number_option

_STRONG_PAUSE = ".!?"
_SOFT_PAUSE = ",;:"


class FalterEffect:
    name: ClassVar[str] = "falter"

    def play(
        self,
        lines: list[Text],
        ctx: RenderContext,
        directive: Directive,
    ) -> None:
        cps = number_option(
            directive, "cps", 14.0, minimum=0.0, exclusive_minimum=True
        )
        hesitation = number_option(directive, "hesitation", 3.0, minimum=1.0)
        seed = integer_option(directive, "seed", 0, minimum=0)

        if ctx.instant:
            ctx.print_static(lines)
            return

        delay = 1.0 / cps
        for line_index, line in enumerate(lines):
            plain = line.plain
            if not plain:
                ctx.output.write_line(line)
                continue

            rng = random.Random(seed + line_index * 1009)
            for count in range(1, len(plain) + 1):
                ctx.output.write_text(line[count - 1 : count])
                character = plain[count - 1]
                wait = delay
                if character in _STRONG_PAUSE:
                    wait *= hesitation
                elif character in _SOFT_PAUSE:
                    wait *= 1.0 + (hesitation - 1.0) / 2.0
                elif character == " ":
                    if rng.random() < 0.35:
                        wait *= hesitation
                elif rng.random() < 0.10:
                    wait *= hesitation
                ctx.pause(wait)
            ctx.output.newline()
