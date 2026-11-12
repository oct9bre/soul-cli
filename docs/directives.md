# Directives

Soul extends Markdown with Pandoc-style fenced divs. A directive wraps the blocks
inside it and changes how they are revealed.

```markdown
::: fade
I kept the porch light on for a week.
:::
```

The opening fence is at least three colons, followed by a directive name and optional
arguments. The closing fence is a line of colons.

## `fade`

Reveals text by resolving it from a dim colour to its final style.

```markdown
::: fade duration=1.2
Some things take longer to surface.
:::
```

| Option | Default | Description |
| --- | --- | --- |
| `duration` | `0.6` | Seconds for the reveal |
| `from` | theme | Starting colour, for example `from=#332b2b` |
| `to` | body colour | Colour the line settles on, for example `to=grey50` |

Without `to`, each span settles on its own themed colour, so bold and inline code keep
their colour. With `to`, the whole line settles on that colour while keeping its
bold, italic, and code attributes. Use `to=` with a slow `duration` to make a line
recede like a memory.

```markdown
::: fade duration=2.4 to=grey50
Some memories arrive, then quietly step back.
:::
```

## `type`

Reveals text one character at a time, with a longer pause after sentence endings.
Characters are appended to the line as they appear; the line is never wiped and
repainted, so fast typing does not flicker.

```markdown
::: type cps=18
I told myself it was for you.
:::
```

| Option | Default | Description |
| --- | --- | --- |
| `cps` | `28` | Characters per second |
| `linger` | `3` | Extra pause multiplier after `.`, `!`, and `?` |

## `pulse`

Breathes toward a highlight colour and returns to the line's normal style. One beat
is a slow inhale and exhale; higher `beats` values repeat it.

```markdown
::: pulse duration=1.6 beats=2 colour=cyan
The room is still here.
:::
```

| Option | Default | Description |
| --- | --- | --- |
| `duration` | `1.2` | Seconds for the whole pulse |
| `beats` | `1` | Whole number of brightness cycles |
| `colour` | theme highlight | Peak colour |

## `reveal`

Starts as a low-contrast mask and resolves into the real words, left to right.
Whitespace and wide characters keep their cells, so the line never changes width.

```markdown
::: reveal duration=1.1 mask=░
The signal does not repeat.
:::
```

| Option | Default | Description |
| --- | --- | --- |
| `duration` | `0.9` | Seconds for the mask to dissolve |
| `mask` | `░` | One or more single-cell placeholder characters, cycled by position |

## `sweep`

Draws the line first, then sends one soft band of light across it. The band enters
from the left, crosses the text, and leaves; the line settles back to its normal
colour. It works best on short lines and headings.

```markdown
::: sweep duration=1.0 colour=white
DEEP FIELD TRANSMISSION
:::
```

| Option | Default | Description |
| --- | --- | --- |
| `duration` | `0.9` | Seconds for the light to cross the line |
| `colour` | theme highlight | Colour of the moving band |

## `pause`

Adds silence. It takes no content.

```markdown
::: pause 1.5
:::
```

| Option | Default | Description |
| --- | --- | --- |
| `duration` | `0.8` | Seconds to wait |

## Rules and limits

- Nesting directives is not supported; Soul reports an error instead of guessing.
- A block may use one content directive (`fade`, `type`, `pulse`, `reveal`, or
  `sweep`). If several are given, the last one wins and a warning is printed.
- `pulse`, `reveal`, and `sweep` are colour effects. Under `--theme mono`,
  `NO_COLOR`, a non-terminal stdout, or `--instant`, they render as ordinary
  static text instead of blinking.
- Inline Markdown (`**bold**`, `*italic*`, `` `code` ``, links) is preserved inside
  directives.
- Unknown directives produce a warning on stderr and render as ordinary text.
- Directive arguments may be written as `name=value` or as a single positional value
  (for example `::: pause 2`).

## Compatibility

`:::` fences are a Pandoc extension, not CommonMark. GitHub renders them as literal
text, so the prose survives but the effect is lost. Keep the effect optional: a letter
should still read without it.
