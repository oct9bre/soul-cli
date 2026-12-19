"""The untype effect: a line is taken back, leaving only an ellipsis."""

from __future__ import annotations

from typing import ClassVar

from rich.text import Text

from soul.document import Directive
from soul.effects.base import RenderContext
from soul.parse.directives import number_option

DEFAULT_LEAVE = "…"


def _with_leave(prefix: Text, leave: str) -> Text:
    if not leave:
        return prefix
    shown = prefix.copy()
    shown.append(leave, style=prefix.style or "soul.body")
    return shown


class UntypeEffect:
    name: ClassVar[str] = "untype"

    def play(
        self,
        lines: list[Text],
        ctx: RenderContext,
        directive: Directive,
    ) -> None:
        hold = number_option(directive, "hold", 0.8, minimum=0.0)
        cps = number_option(
            directive, "cps", 28.0, minimum=0.0, exclusive_minimum=True
        )
        leave = directive.options.get("leave", DEFAULT_LEAVE)

        if ctx.instant:
            ctx.print_static(lines)
            return

        delay = 1.0 / cps

        for line in lines:
            plain = line.plain
            if not plain:
                ctx.output.write_line(line)
                continue

            ctx.output.rewrite_line(line, erase=False)
            ctx.pause(hold)
            for remaining in range(len(plain) - 1, -1, -1):
                ctx.output.rewrite_line(
                    _with_leave(line[:remaining], leave), erase=True
                )
                ctx.pause(delay)
            ctx.output.newline()
