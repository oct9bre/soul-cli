"""External directive plugins discovered through package entry points.

A plugin is an installed Python distribution that declares an entry point in
the ``soul.directives`` group::

    [project.entry-points."soul.directives"]
    sparkle = "my_package.effects:SparkleEffect"

The entry point name is the directive name. The target must be a class with a
no-argument constructor implementing :class:`soul.effects.base.Effect`.
Plugin classes may optionally declare an ``OPTIONS`` collection and a
``validate_directive`` classmethod. Discovery failures never stop Soul: the
broken directive is treated as unknown and the reason is kept here for
diagnostics.
"""

from __future__ import annotations

import importlib.metadata
import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import TYPE_CHECKING, cast

if TYPE_CHECKING:
    from soul.document import Directive
    from soul.effects.base import Effect

ENTRY_POINT_GROUP = "soul.directives"
_DIRECTIVE_NAME = re.compile(r"^[a-z][a-z0-9_-]*$")


@dataclass(frozen=True)
class DirectivePlugin:
    """A discovered external directive and its effect class."""

    name: str
    effect: type[Effect]
    options: frozenset[str] | None = None
    validator: Callable[[Directive], object] | None = None


_PLUGINS: dict[str, DirectivePlugin] | None = None
_FAILURES: dict[str, str] = {}


def _read_options(effect: type[object]) -> tuple[frozenset[str] | None, str | None]:
    raw = getattr(effect, "OPTIONS", None)
    if raw is None:
        return None, None
    if not isinstance(raw, (tuple, list, set, frozenset)) or not all(
        isinstance(item, str) for item in raw
    ):
        return None, "OPTIONS must be a collection of option names"
    return frozenset(raw), None


def _read_validator(
    effect: type[object],
) -> tuple[Callable[[Directive], object] | None, str | None]:
    raw = getattr(effect, "validate_directive", None)
    if raw is None:
        return None, None
    if not callable(raw):
        return None, "validate_directive must be callable"
    return cast("Callable[[Directive], object]", raw), None


def _discover() -> tuple[dict[str, DirectivePlugin], dict[str, str]]:
    plugins: dict[str, DirectivePlugin] = {}
    failures: dict[str, str] = {}

    try:
        entries = importlib.metadata.entry_points(group=ENTRY_POINT_GROUP)
    except Exception as exc:  # pragma: no cover - metadata backend failure
        failures[ENTRY_POINT_GROUP] = f"could not read entry points: {exc}"
        return plugins, failures

    named: list[tuple[str, importlib.metadata.EntryPoint]] = []
    for entry in sorted(entries, key=lambda item: item.name):
        raw_name = entry.name.strip().lower()
        if not _DIRECTIVE_NAME.fullmatch(raw_name):
            failures[entry.name] = (
                f"invalid directive name '{entry.name}'; "
                "use lowercase letters, digits, '_' or '-'"
            )
            continue
        named.append((raw_name, entry))

    counts: dict[str, int] = {}
    for name, _entry in named:
        counts[name] = counts.get(name, 0) + 1

    for name, entry in named:
        if counts[name] > 1:
            failures[name] = "duplicate entry point for directive"
            continue
        try:
            loaded = entry.load()
        except Exception as exc:
            failures[name] = f"entry point failed to load: {exc}"
            continue

        if not isinstance(loaded, type):
            failures[name] = "entry point must point to an effect class"
            continue
        if not callable(getattr(loaded, "play", None)):
            failures[name] = "effect class must define play(lines, ctx, directive)"
            continue
        declared = getattr(loaded, "name", None)
        if not isinstance(declared, str) or declared.lower() != name:
            failures[name] = f"effect class name must be '{name}'"
            continue

        options, options_error = _read_options(loaded)
        if options_error is not None:
            failures[name] = options_error
            continue
        validator, validator_error = _read_validator(loaded)
        if validator_error is not None:
            failures[name] = validator_error
            continue

        plugins[name] = DirectivePlugin(
            name=name,
            effect=cast("type[Effect]", loaded),
            options=options,
            validator=validator,
        )

    return plugins, failures


def _ensure_discovered() -> dict[str, DirectivePlugin]:
    global _PLUGINS, _FAILURES
    if _PLUGINS is None:
        _PLUGINS, _FAILURES = _discover()
    return _PLUGINS


def plugins() -> Mapping[str, DirectivePlugin]:
    """Return discovered external directives, keyed by directive name."""
    return MappingProxyType(_ensure_discovered())


def plugin_for(name: str) -> DirectivePlugin | None:
    """Return the plugin for a directive name, if one loaded cleanly."""
    return _ensure_discovered().get(name.lower())


def plugin_failures() -> Mapping[str, str]:
    """Return entry points that could not be loaded or validated."""
    _ensure_discovered()
    return MappingProxyType(_FAILURES)


def reset_plugins() -> None:
    """Forget discovered plugins so metadata is read again on next use."""
    global _PLUGINS, _FAILURES
    _PLUGINS = None
    _FAILURES = {}
