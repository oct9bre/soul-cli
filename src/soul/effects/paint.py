"""Shared colour and frame helpers for effects that repaint a line in place.

The effects here must never change a line's length or move the cursor between
lines. They either blend the existing styles toward a colour (`fade`, `pulse`,
`sweep`) or replace characters at the same cell positions (`reveal`).
"""

from __future__ import annotations

import math
from collections.abc import Sequence

from rich.color import Color
from rich.color_triplet import ColorTriplet
from rich.console import Console
from rich.style import Style
from rich.text import Span, Text

from soul.effects.base import RenderContext

# Bound the work a single effect can schedule, even for absurd durations.
_MAX_FRAMES = 900


def ease_out_cubic(progress: float) -> float:
    return 1.0 - (1.0 - progress) ** 3


def frame_plan(duration: float, speed: float, fps: int) -> tuple[int, float]:
    """Return (number of frames, per-frame delay before speed scaling).

    Playback speed changes how long an effect *lasts*, never how smoothly it is
    drawn: slowing playback adds frames instead of spacing the same frames
    further apart. The returned delay is divided by `speed` by the render
    context, so the total wall time stays `duration / speed`.
    """
    speed = max(speed, 0.01)
    wall = duration / speed
    frames = max(3, min(_MAX_FRAMES, round(wall * fps)))
    return frames, duration / frames


def mix_triplets(
    first: ColorTriplet,
    second: ColorTriplet,
    progress: float,
) -> Color:
    """Blend two truecolour triplets into a Rich `Color`."""
    progress = min(1.0, max(0.0, progress))
    return Color.from_triplet(
        ColorTriplet(
            round(first.red + (second.red - first.red) * progress),
            round(first.green + (second.green - first.green) * progress),
            round(first.blue + (second.blue - first.blue) * progress),
        )
    )


def blend(start: Color, end: Color, progress: float) -> Color:
    return mix_triplets(start.get_truecolor(), end.get_truecolor(), progress)


def resolve_style(console: Console, name: str | Style | None) -> Style | None:
    if name is None:
        return Style()
    if isinstance(name, Style):
        return name
    try:
        return console.get_style(name)
    except Exception:
        return None


def fallback_color(console: Console, ctx: RenderContext) -> Color:
    style = resolve_style(console, "soul.body")
    if style is not None and style.color is not None:
        return style.color
    return Color.parse(ctx.theme.fade_to)


def char_styles(line: Text, console: Console, ctx: RenderContext) -> list[Style]:
    """Resolve the final, rendered style of every character in a line."""
    count = len(line.plain)
    base = resolve_style(console, line.style or "soul.body") or Style()
    styles = [base] * count
    for span in line.spans:
        resolved = resolve_style(console, span.style) or Style()
        for index in range(max(0, span.start), min(count, span.end)):
            styles[index] = styles[index] + resolved
    return styles


def tint_style(
    style: Style,
    ctx: RenderContext,
    peak: Color,
    amount: float,
) -> Style:
    """Move a style's colour toward `peak` without losing its attributes."""
    target = style.color or fallback_color(ctx.output.console, ctx)
    return style + Style(color=blend(target, peak, amount))


def styled_text(plain: str, styles: Sequence[Style]) -> Text:
    """Build a line from per-character styles, merging equal neighbours."""
    if not plain:
        return Text("")
    result = Text(plain)
    start = 0
    current = styles[0]
    for index in range(1, len(styles)):
        if styles[index] != current:
            result.spans.append(Span(start, index, current))
            start = index
            current = styles[index]
    result.spans.append(Span(start, len(styles), current))
    return result


def tint_line(
    line: Text,
    ctx: RenderContext,
    peak: Color,
    amount: float | Sequence[float],
) -> Text:
    """Tint a line toward `peak`, uniformly or per character."""
    styles = char_styles(line, ctx.output.console, ctx)
    if isinstance(amount, (int, float)):
        amounts = [float(amount)] * len(styles)
    else:
        amounts = [float(value) for value in amount]
    tinted = [
        tint_style(style, ctx, peak, min(1.0, max(0.0, value)))
        for style, value in zip(styles, amounts, strict=False)
    ]
    return styled_text(line.plain, tinted)


def dim_style(style: Style, ctx: RenderContext) -> Style:
    """A low-contrast version of a style, for masks and placeholders."""
    target = style.color or fallback_color(ctx.output.console, ctx)
    return style + Style(color=blend(target, Color.parse(ctx.theme.fade_from), 0.7))


def gaussian_window(
    count: int,
    center: float,
    sigma: float,
    *,
    peak: float = 0.85,
) -> list[float]:
    """A smooth band of intensity centred on `center`."""
    if sigma <= 0:
        return [0.0] * count
    return [
        peak * math.exp(-0.5 * ((index - center) / sigma) ** 2)
        for index in range(count)
    ]
