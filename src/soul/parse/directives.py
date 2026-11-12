"""Parsing and validation of Soul's `::: name` directives."""

from __future__ import annotations

import math
import re
import shlex

from rich.color import Color

from soul.document import Directive

KNOWN_DIRECTIVES = ("fade", "type", "pause")

_ALLOWED_OPTIONS = {
    "fade": {"duration", "from"},
    "type": {"cps", "linger"},
    "pause": {"duration"},
}

_UNKNOWN_INLINE = re.compile(r"^ {0,3}:{3,}\s*([A-Za-z][\w-]*)")


class MarkupError(ValueError):
    """Document markup that Soul cannot interpret safely."""


def directive_names() -> tuple[str, ...]:
    return KNOWN_DIRECTIVES


def parse_directive(name: str, info: str) -> Directive:
    """Build a directive from a container token's info string."""
    tail = info.strip()
    if tail.lower().startswith(name.lower()):
        tail = tail[len(name) :].strip()
    try:
        tokens = shlex.split(tail)
    except ValueError as exc:
        raise MarkupError(f"directive '::: {name}': {exc}") from None

    options: dict[str, str] = {}
    args: list[str] = []
    for token in tokens:
        if "=" in token:
            key, value = token.split("=", 1)
            key = key.strip()
            if not key:
                raise MarkupError(f"directive '::: {name}': empty option name")
            if key in options:
                raise MarkupError(f"directive '::: {name}': option '{key}' given twice")
            options[key] = value.strip()
        else:
            args.append(token)
    return Directive(name=name.lower(), args=tuple(args), options=options)


def first_arg(directive: Directive, key: str) -> str | None:
    """Return a key=value option or the single positional argument."""
    if key in directive.options:
        if directive.args:
            raise MarkupError(
                f"directive '::: {directive.name}': give '{key}' as a value or "
                "as a positional argument, not both"
            )
        return directive.options[key]
    if directive.args:
        if len(directive.args) > 1:
            raise MarkupError(
                f"directive '::: {directive.name}': expected one value, "
                f"got {len(directive.args)}"
            )
        return directive.args[0]
    return None


def number_option(
    directive: Directive,
    key: str,
    default: float,
    *,
    minimum: float = 0.0,
    exclusive_minimum: bool = False,
) -> float:
    raw = first_arg(directive, key)
    if raw is None:
        return default
    try:
        value = float(raw)
    except ValueError:
        raise MarkupError(
            f"directive '::: {directive.name}': {key} must be a number, got {raw!r}"
        ) from None
    if not math.isfinite(value):
        raise MarkupError(
            f"directive '::: {directive.name}': {key} must be finite, got {raw!r}"
        )
    if value < minimum or (exclusive_minimum and value == minimum):
        comparator = "greater than" if exclusive_minimum else "at least"
        raise MarkupError(
            f"directive '::: {directive.name}': {key} must be {comparator} "
            f"{minimum}, got {raw!r}"
        )
    return value


def validate_directive(directive: Directive) -> list[str]:
    """Validate a directive, returning non-fatal warnings."""
    name = directive.name
    if name not in _ALLOWED_OPTIONS:
        raise MarkupError(f"unknown directive '::: {name}'")

    warnings: list[str] = []
    allowed = _ALLOWED_OPTIONS[name]
    for key in directive.options:
        if key not in allowed:
            warnings.append(
                f"directive '::: {name}': unknown option '{key}' ignored "
                f"(known: {', '.join(sorted(allowed))})"
            )

    if name == "fade":
        number_option(directive, "duration", 0.6, minimum=0.0, exclusive_minimum=True)
        raw_from = directive.options.get("from")
        if raw_from is not None:
            try:
                Color.parse(raw_from)
            except Exception:
                raise MarkupError(
                    f"directive '::: fade': from must be a colour, got {raw_from!r}"
                ) from None
    elif name == "type":
        number_option(directive, "cps", 28.0, minimum=0.0, exclusive_minimum=True)
        number_option(directive, "linger", 3.0, minimum=1.0)
    elif name == "pause":
        number_option(directive, "duration", 0.8, minimum=0.0)
    return warnings


def unknown_directive(text: str) -> str | None:
    """Return an unknown directive name if this paragraph is one."""
    match = _UNKNOWN_INLINE.match(text)
    if match and match.group(1).lower() not in KNOWN_DIRECTIVES:
        return match.group(1)
    return None
