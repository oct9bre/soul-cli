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
- A block may use one content directive (`fade` or `type`). If several are given,
  the last one wins and a warning is printed.
- Inline Markdown (`**bold**`, `*italic*`, `` `code` ``, links) is preserved inside
  directives.
- Unknown directives produce a warning on stderr and render as ordinary text.
- Directive arguments may be written as `name=value` or as a single positional value
  (for example `::: pause 2`).

## Compatibility

`:::` fences are a Pandoc extension, not CommonMark. GitHub renders them as literal
text, so the prose survives but the effect is lost. Keep the effect optional: a letter
should still read without it.
