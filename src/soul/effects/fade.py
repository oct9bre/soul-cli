"""The fade effect: resolve a line from one colour to another."""

from __future__ import annotations

from rich.color import Color
from rich.style import Style
from rich.text import Span, Text

from soul.document import Directive
from soul.effects.base import RenderContext
from soul.effects.paint import (
    blend,
    ease_out_cubic,
    fallback_color,
    frame_plan,
    resolve_style,
)
from soul.parse.directives import colour_option, number_option


def _blend_line(
    line: Text,
    ctx: RenderContext,
    start: Color,
    progress: float,
    *,
    end: Color | None = None,
) -> Text:
    console = ctx.output.console
    fallback = fallback_color(console, ctx)

    base_style = resolve_style(console, line.style or "soul.body") or Style()
    base_target = end or base_style.color or fallback
    frame = Text(
        line.plain,
        style=base_style + Style(color=blend(start, base_target, progress)),
    )
    for span in line.spans:
        style = resolve_style(console, span.style) or Style()
        target = end or style.color or fallback
        frame.spans.append(
            Span(
                span.start,
                span.end,
                style + Style(color=blend(start, target, progress)),
            )
        )
    return frame


class FadeEffect:
    name = "fade"

    def play(
        self,
        lines: list[Text],
        ctx: RenderContext,
        directive: Directive,
    ) -> None:
        duration = number_option(
            directive, "duration", 0.6, minimum=0.0, exclusive_minimum=True
        )
        to = colour_option(directive, "to")

        if ctx.instant:
            self._print_static(lines, ctx, to)
            return

        if ctx.capabilities.color and ctx.theme.color:
            self._colour_fade(lines, ctx, directive, duration, to)
        else:
            # Without colour there is no gradient to draw, and a two-frame
            # `dim -> normal` swap is a blink, not a fade. Stay still instead.
            ctx.print_static(lines)

    def _print_static(
        self,
        lines: list[Text],
        ctx: RenderContext,
        to: Color | None,
    ) -> None:
        if to is None or not (ctx.capabilities.color and ctx.theme.color):
            ctx.print_static(lines)
            return
        # `--instant` must show the same final frame the animation settles on.
        ctx.print_static([_blend_line(line, ctx, to, 1.0, end=to) for line in lines])

    def _colour_fade(
        self,
        lines: list[Text],
        ctx: RenderContext,
        directive: Directive,
        duration: float,
        to: Color | None,
    ) -> None:
        raw_from = directive.options.get("from", ctx.theme.fade_from)
        start = colour_option(directive, "from", ctx.theme.fade_from)
        assert start is not None
        frames, step_delay = frame_plan(duration, ctx.speed, ctx.fps)

        for line in lines:
            if not line.plain:
                ctx.output.write_line(line)
                continue
            for step in range(frames):
                progress = ease_out_cubic(step / frames)
                ctx.output.rewrite_line(
                    _blend_line(line, ctx, start, progress, end=to),
                    erase=False,
                )
                ctx.pause(step_delay)
            final = line if to is None else _blend_line(line, ctx, start, 1.0, end=to)
            ctx.output.rewrite_line(final, erase=False)
            ctx.output.newline()
