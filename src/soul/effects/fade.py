"""The fade effect: resolve a line out of the dark.

The only effect that needs to rewrite a line in place, which is why it was
built first. Everything else reuses the same primitive.
"""

from __future__ import annotations

from rich.color import Color, ColorTriplet
from rich.console import Console
from rich.style import Style
from rich.text import Span, Text

from soul.document import Directive
from soul.effects.base import RenderContext
from soul.parse.directives import number_option


def ease_out_cubic(progress: float) -> float:
    return 1.0 - (1.0 - progress) ** 3


def blend(start: Color, end: Color, progress: float) -> Color:
    progress = min(1.0, max(0.0, progress))
    first = start.get_truecolor()
    second = end.get_truecolor()
    return Color.from_triplet(
        ColorTriplet(
            round(first.red + (second.red - first.red) * progress),
            round(first.green + (second.green - first.green) * progress),
            round(first.blue + (second.blue - first.blue) * progress),
        )
    )


def resolve_style(console: Console, name: str) -> Style | None:
    try:
        return console.get_style(name)
    except Exception:
        return None


def _fallback_color(console: Console, ctx: RenderContext) -> Color:
    style = resolve_style(console, "soul.body")
    if style is not None and style.color is not None:
        return style.color
    return Color.parse(ctx.theme.fade_to)


def _blend_line(
    line: Text,
    ctx: RenderContext,
    start: Color,
    progress: float,
) -> Text:
    console = ctx.output.console
    fallback = _fallback_color(console, ctx)

    base_style = resolve_style(console, line.style or "soul.body") or Style()
    base_target = base_style.color or fallback
    frame = Text(
        line.plain,
        style=base_style + Style(color=blend(start, base_target, progress)),
    )
    for span in line.spans:
        style = resolve_style(console, span.style) or Style()
        target = style.color or fallback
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
        if ctx.instant:
            ctx.print_static(lines)
            return

        if ctx.capabilities.color and ctx.theme.color:
            self._colour_fade(lines, ctx, directive, duration)
        else:
            self._dim_fade(lines, ctx, duration)

    def _colour_fade(
        self,
        lines: list[Text],
        ctx: RenderContext,
        directive: Directive,
        duration: float,
    ) -> None:
        raw_from = directive.options.get("from", ctx.theme.fade_from)
        start = Color.parse(raw_from)
        steps = max(3, min(60, int(duration * ctx.fps)))

        for line in lines:
            if not line.plain:
                ctx.output.write_line(line)
                continue
            for step in range(steps):
                progress = ease_out_cubic(step / steps)
                ctx.output.rewrite_line(_blend_line(line, ctx, start, progress))
                ctx.pause(duration / steps)
            ctx.output.rewrite_line(line)
            ctx.output.newline()

    def _dim_fade(
        self,
        lines: list[Text],
        ctx: RenderContext,
        duration: float,
    ) -> None:
        for line in lines:
            if not line.plain:
                ctx.output.write_line(line)
                continue
            ctx.output.rewrite_line(Text(line.plain, style="dim"))
            ctx.pause(duration / 2)
            ctx.output.rewrite_line(line)
            ctx.output.newline()
