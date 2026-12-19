# Directive plugins

Soul can load external effects from installed Python packages through
[`importlib.metadata` entry points](https://packaging.python.org/en/latest/specifications/entry-points/).
No fork or edit to Soul is needed: an installed package declares a directive
name and an effect class, and Soul parses, validates, and plays it like a
built-in.

## Entry point contract

Declare an entry point in the `soul.directives` group. The entry point name is
the directive name (lowercase letters, digits, `_` or `-`); the value points to
a class:

```toml
# my_sparkle_package/pyproject.toml
[project.entry-points."soul.directives"]
sparkle = "my_sparkle_package.effects:SparkleEffect"
```

The class must:

- have the same lowercase `name` as the entry point;
- be constructible with no arguments;
- implement `play(self, lines, ctx, directive)` following
  [`Effect`](../src/soul/effects/base.py).

It may optionally declare:

- `OPTIONS`: a collection of allowed option names. If present, unknown options
  produce the same warning as built-in directives; if absent, the plugin accepts
  any option keys and reads them itself.
- `validate_directive(cls, directive)` as a classmethod. It can raise
  `soul.parse.MarkupError` to reject a document, or return warning strings / an
  iterable of warning strings / `None`.

```python
from __future__ import annotations

from rich.color import Color
from rich.text import Text

from soul.document import Directive
from soul.effects.base import RenderContext
from soul.parse import MarkupError


class SparkleEffect:
    name = "sparkle"
    OPTIONS = ("colour",)

    @classmethod
    def validate_directive(cls, directive: Directive) -> list[str]:
        raw = directive.options.get("colour")
        if raw is not None:
            try:
                Color.parse(raw)
            except Exception:
                raise MarkupError(
                    f"directive '::: sparkle': colour must be a colour, got {raw!r}"
                ) from None
        return []

    def play(
        self,
        lines: list[Text],
        ctx: RenderContext,
        directive: Directive,
    ) -> None:
        colour = directive.options.get("colour", "yellow")
        for line in lines:
            styled = line.copy()
            styled.stylize(colour)
            ctx.output.write_line(styled)
```

Since the class is registered under the directive name, it works in container
blocks and inline tags:

```markdown
::: sparkle colour=cyan
The lamp answers.
:::

[sparkle:colour=cyan]The lamp answers.[/sparkle]
```

## Resolution and precedence

- `soul.parse.directives.directive_names()` returns built-ins followed by
  loaded plugin names; parsing builds its container grammar and inline-tag
  recognition from that list.
- `soul.effects.registry.resolve(name)` returns the built-in effect first. A
  plugin cannot override a built-in directive name.
- Plugins are discovered once and cached. Call
  `soul.plugins.reset_plugins()` to force fresh metadata discovery (useful in
  tests and long-lived embedding processes).
- An unknown plugin directive still degrades gracefully: Soul warns on stderr
  and renders the block as ordinary text.

## Failure handling

Discovery failures never stop Soul. A plugin is ignored when its entry point
fails to load, does not point to a class, lacks `play`, has a mismatched
`name`, declares invalid `OPTIONS` or `validate_directive`, uses an invalid
directive name, or is duplicated by another entry point. The reasons are
available from `soul.plugins.plugin_failures()` keyed by entry point name.

A validation error raised by a plugin during parsing is reported as a normal
Soul markup error (exit code 1 with a message on stderr). Since plugins execute
Python code from installed packages, only install packages you trust.
