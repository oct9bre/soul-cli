# Directives

Soul extends Markdown with two ways to add pacing, silence, and visual effects to your prose:
1. **Container Blocks**: Pandoc-style fenced divs (`::: directive ... :::`).
2. **Inline Tags**: CSS/Rich-style inline tags (`[effect:options]...[/effect]`).

Both methods support identical options and drive Soul's live runtime animation loop.

---

## Syntax Options

### Container Blocks
```markdown
::: fade duration=1.2
Some things take longer to surface.
:::
```

### Inline Tags
```markdown
[fade:duration=1.2]Some things take longer to surface.[/fade]
```

---

## Effect Reference

### `fade`
Reveals text by resolving it from a dim colour to its final style.

```markdown
::: fade duration=1.2 from=#0b1020 to=grey70
A room can hold the shape of someone who has left it.
:::

[fade:duration=1.4;from=grey50;to=#3a3a3a]Except the dust, which has been falling toward the floor for years.[/fade]
```

| Option | Default | Description |
| --- | --- | --- |
| `duration` | `0.6` | Seconds for the reveal |
| `from` | theme | Starting colour, for example `from=#332b2b` |
| `to` | body colour | Colour the line settles on, for example `to=grey50` |

---

### `type`
Reveals text one character at a time, with a longer pause after sentence endings. The line is never wiped and repainted, so fast typing does not flicker.

```markdown
::: type cps=30 linger=4
At 2 a.m. the streets remembered they were rivers.
:::

[type:cps=18]I told myself it was for you.[/type]
```

| Option | Default | Description |
| --- | --- | --- |
| `cps` | `28` | Characters per second |
| `linger` | `3` | Extra pause multiplier after `.`, `!`, and `?` |

---

### `pulse`
Breathes toward a highlight colour and returns to the line's normal style. One beat is a slow inhale and exhale; higher `beats` values repeat it.

```markdown
::: pulse duration=1.0 beats=2 colour=orange1
Nothing in the room is breathing.
:::

[pulse:colour=cyan]The lamp still answers when you touch the switch.[/pulse]
```

| Option | Default | Description |
| --- | --- | --- |
| `duration` | `1.2` | Seconds for the whole pulse |
| `beats` | `1` | Whole number of brightness cycles |
| `colour` | theme highlight | Peak colour |

---

### `reveal`
Starts as a low-contrast mask and resolves into the real words, left to right. Whitespace and wide characters keep their cells, so the line never changes width.

```markdown
::: reveal duration=0.8 mask=+
The windows have been open all night.
:::

[reveal]Every object remembers the last hand that moved it.[/reveal]
```

| Option | Default | Description |
| --- | --- | --- |
| `duration` | `0.9` | Seconds for the mask to dissolve |
| `mask` | `░` | One or more single-cell placeholder characters, cycled by position |

---

### `sweep`
Draws the line first, then sends one soft band of light across it. The band enters from the left, crosses the text, and leaves; the line settles back to its normal colour.

```markdown
::: sweep duration=1.0 colour=deep_sky_blue1
and the light, which has not decided where to land
:::

[sweep]THE HOUSE IS LISTENING[/sweep]
```

| Option | Default | Description |
| --- | --- | --- |
| `duration` | `0.9` | Seconds for the light to cross the line |
| `colour` | theme highlight | Colour of the moving band |

---

### `glitch`
Characters randomly scramble, flicker, and shift until snapping into focus. Perfect for corrupted data or breaking thoughts.

```markdown
::: glitch duration=0.8 intensity=0.3
TRANSMISSION CORRUPTED
:::

[glitch:duration=1.0;intensity=0.5]TRANSMISSION CORRUPTED[/glitch]
```

| Option | Default | Description |
| --- | --- | --- |
| `duration` | `0.8` | Seconds for the glitch to resolve |
| `intensity` | `0.3` | Corruption magnitude (0.01 to 1.0) |
| `chars` | *various* | Characters used for corruption noise |

---

### `pause`
Adds silence. It takes no content in container blocks.


```markdown
::: pause 1.5
:::

::: pause duration=0.6
:::
```

| Option | Default | Description |
| --- | --- | --- |
| `duration` | `0.8` | Seconds to wait |

---

## Rules and Limits

- Nesting directives is not supported; Soul reports an error instead of guessing.
- A block may use one content directive (`fade`, `type`, `pulse`, `reveal`, or `sweep`). If several are given, the last one wins and a warning is printed.
- `pulse`, `reveal`, and `sweep` are colour effects. Under `--theme mono`, `NO_COLOR`, a non-terminal stdout, or `--instant`, they render as ordinary static text instead of blinking.
- Inline Markdown (`**bold**`, `*italic*`, `` `code` ``, links) is preserved inside directives.
- Unknown directives produce a warning on stderr and render as ordinary text.
- Directive arguments may be written as `name=value` or as a single positional value (for example `::: pause 2` or `[type:120]`).
