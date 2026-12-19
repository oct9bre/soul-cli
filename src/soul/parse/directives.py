"""Parsing and validation of Soul's `::: name` directives."""

from __future__ import annotations

import math
import re
import shlex
from collections.abc import Iterable

from rich.cells import cell_len
from rich.color import Color

from soul.document import Directive
from soul.plugins import plugin_for, plugins

KNOWN_DIRECTIVES = (
    "fade",
    "type",
    "pause",
    "pulse",
    "reveal",
    "sweep",
    "glitch",
    "erode",
    "echo",
    "blink",
    "untype",
    "strike",
    "assemble",
    "flash",
    "falter",
)

_INLINE_TAG_RE = re.compile(r"\[([a-zA-Z][\w-]*)(?::([^\]]+))?\](.*?)\[/\1\]", re.DOTALL)
INLINE_TAG_RE = _INLINE_TAG_RE
_ALLOWED_OPTIONS = {
    "fade": {"duration", "from", "to"},
    "type": {"cps", "linger"},
    "pause": {"duration"},
    "pulse": {"duration", "beats", "colour"},
    "reveal": {"duration", "mask"},
    "sweep": {"duration", "colour"},
    "glitch": {"duration", "intensity", "chars"},
    "erode": {"duration", "hold", "grain"},
    "echo": {"times", "gap", "decay"},
    "blink": {"duration", "interval", "mark"},
    "untype": {"hold", "cps", "leave"},
    "strike": {"hold", "duration"},
    "assemble": {"duration", "seed", "grain"},
    "flash": {"times", "interval"},
    "falter": {"cps", "hesitation", "seed"},
}

_UNKNOWN_INLINE = re.compile(r"^ {0,3}:{3,}\s*([A-Za-z][\w-]*)")


class MarkupError(ValueError):
    """Document markup that Soul cannot interpret safely."""


def directive_names() -> tuple[str, ...]:
    """All directive names Soul can parse: built-ins plus loaded plugins."""
    external = tuple(name for name in sorted(plugins()) if name not in KNOWN_DIRECTIVES)
    return KNOWN_DIRECTIVES + external


def is_known_directive(name: str) -> bool:
    key = name.lower()
    return key in KNOWN_DIRECTIVES or plugin_for(key) is not None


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


def parse_inline_tag(name: str, params: str) -> Directive:
    """Build a directive from an inline tag parameter string (e.g. duration=1.4;from=a;to=b)."""
    tail = params.strip()
    options: dict[str, str] = {}
    args: list[str] = []
    if tail:
        parts = tail.split(";")
        for part in parts:
            part = part.strip()
            if not part:
                continue
            if "=" in part:
                key, value = part.split("=", 1)
                key = key.strip()
                if not key:
                    raise MarkupError(f"tag '[{name}]': empty option name")
                if key in options:
                    raise MarkupError(f"tag '[{name}]': option '{key}' given twice")
                options[key] = value.strip()
            else:
                args.append(part)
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


def integer_option(
    directive: Directive,
    key: str,
    default: int,
    *,
    minimum: int = 1,
) -> int:
    value = number_option(directive, key, float(default), minimum=float(minimum))
    if value != int(value):
        raise MarkupError(
            f"directive '::: {directive.name}': {key} must be a whole number, "
            f"got {value:g}"
        )
    return int(value)


def colour_option(
    directive: Directive,
    key: str,
    default: str | None = None,
) -> Color | None:
    raw = directive.options.get(key, default)
    if raw is None:
        return None
    try:
        return Color.parse(raw)
    except Exception:
        raise MarkupError(
            f"directive '::: {directive.name}': {key} must be a colour, "
            f"got {raw!r}"
        ) from None


def _plugin_warnings(result: object) -> list[str]:
    if result is None:
        return []
    if isinstance(result, str):
        return [result]
    if isinstance(result, Iterable):
        warnings: list[str] = []
        for item in result:
            if not isinstance(item, str):
                raise MarkupError("plugin validation warnings must be strings")
            warnings.append(item)
        return warnings
    raise MarkupError("plugin validation must return warnings or None")


def _validate_plugin(name: str, directive: Directive) -> list[str]:
    plugin = plugin_for(name)
    if plugin is None:
        raise MarkupError(f"unknown directive '::: {name}'")
    warnings: list[str] = []
    if plugin.options is not None:
        for key in directive.options:
            if key not in plugin.options:
                warnings.append(
                    f"directive '::: {name}': unknown option '{key}' ignored "
                    f"(known: {', '.join(sorted(plugin.options))})"
                )
    if plugin.validator is not None:
        try:
            result = plugin.validator(directive)
        except MarkupError:
            raise
        except Exception as exc:
            raise MarkupError(
                f"directive '::: {name}': plugin validation failed: {exc}"
            ) from None
        warnings.extend(_plugin_warnings(result))
    return warnings


def validate_directive(directive: Directive) -> list[str]:
    """Validate a directive, returning non-fatal warnings."""
    name = directive.name
    if name not in _ALLOWED_OPTIONS:
        return _validate_plugin(name, directive)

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
        colour_option(directive, "from")
        colour_option(directive, "to")
    elif name == "type":
        number_option(directive, "cps", 28.0, minimum=0.0, exclusive_minimum=True)
        number_option(directive, "linger", 3.0, minimum=1.0)
    elif name == "pause":
        number_option(directive, "duration", 0.8, minimum=0.0)
    elif name == "pulse":
        number_option(directive, "duration", 1.2, minimum=0.0, exclusive_minimum=True)
        integer_option(directive, "beats", 1, minimum=1)
        colour_option(directive, "colour")
    elif name == "reveal":
        number_option(directive, "duration", 0.9, minimum=0.0, exclusive_minimum=True)
        mask = directive.options.get("mask")
        if mask is not None:
            if not mask:
                raise MarkupError(
                    "directive '::: reveal': mask must be at least one character"
                )
            if any(cell_len(character) != 1 for character in mask):
                raise MarkupError(
                    "directive '::: reveal': mask must contain single-cell characters"
                )
    elif name == "sweep":
        number_option(directive, "duration", 0.9, minimum=0.0, exclusive_minimum=True)
        colour_option(directive, "colour")
    elif name == "glitch":
        number_option(directive, "duration", 0.8, minimum=0.0, exclusive_minimum=True)
        number_option(directive, "intensity", 0.3, minimum=0.01)
        _validate_grain(directive, "chars")
    elif name == "erode":
        number_option(directive, "duration", 1.2, minimum=0.0, exclusive_minimum=True)
        number_option(directive, "hold", 0.5, minimum=0.0)
        _validate_grain(directive, "grain")
    elif name == "echo":
        if integer_option(directive, "times", 2, minimum=1) > 12:
            raise MarkupError("directive '::: echo': times must be at most 12")
        number_option(directive, "gap", 0.25, minimum=0.0)
        decay = number_option(directive, "decay", 0.5, minimum=0.0)
        if decay > 1.0:
            raise MarkupError(
                "directive '::: echo': decay must be between 0 and 1, "
                f"got {directive.options.get('decay')!r}"
            )
    elif name == "blink":
        number_option(directive, "duration", 1.0, minimum=0.0, exclusive_minimum=True)
        number_option(directive, "interval", 0.4, minimum=0.05)
        mark = directive.options.get("mark")
        if mark is not None:
            if not mark:
                raise MarkupError(
                    "directive '::: blink': mark must be at least one character"
                )
            if any(cell_len(character) != 1 for character in mark):
                raise MarkupError(
                    "directive '::: blink': mark must contain single-cell characters"
                )
    elif name == "untype":
        number_option(directive, "hold", 0.8, minimum=0.0)
        number_option(directive, "cps", 28.0, minimum=0.0, exclusive_minimum=True)
        leave = directive.options.get("leave")
        if leave is not None and any(cell_len(character) != 1 for character in leave):
            raise MarkupError(
                "directive '::: untype': leave must contain single-cell characters"
            )
    elif name == "strike":
        number_option(directive, "hold", 0.6, minimum=0.0)
        number_option(directive, "duration", 0.8, minimum=0.0, exclusive_minimum=True)
    elif name == "assemble":
        number_option(directive, "duration", 1.0, minimum=0.0, exclusive_minimum=True)
        integer_option(directive, "seed", 0, minimum=0)
        _validate_grain(directive, "grain")
    elif name == "flash":
        if integer_option(directive, "times", 1, minimum=1) > 12:
            raise MarkupError("directive '::: flash': times must be at most 12")
        number_option(directive, "interval", 0.16, minimum=0.01)
    elif name == "falter":
        number_option(directive, "cps", 14.0, minimum=0.0, exclusive_minimum=True)
        number_option(directive, "hesitation", 3.0, minimum=1.0)
        integer_option(directive, "seed", 0, minimum=0)
    return warnings


def _validate_grain(directive: Directive, key: str) -> None:
    grain = directive.options.get(key)
    if grain is None:
        return
    if not grain:
        raise MarkupError(
            f"directive '::: {directive.name}': {key} must be at least one character"
        )
    if any(cell_len(character) != 1 for character in grain):
        raise MarkupError(
            f"directive '::: {directive.name}': {key} must contain single-cell characters"
        )


def unknown_directive(text: str) -> str | None:
    """Return an unknown directive name if this paragraph is one."""
    match = _UNKNOWN_INLINE.match(text)
    if match and not is_known_directive(match.group(1)):
        return match.group(1)
    return None
