# Directives

Soul extends Markdown with two ways to add pacing, silence, and visual effects to your prose:
1. **Container Blocks**: Pandoc-style fenced divs (`::: directive ... :::`).
2. **Inline Tags**: a line-level shorthand (`[effect:options]...[/effect]`).

An inline tag that opens at the start of a line and closes at the end of the same
or a later line expands to the equivalent container block, so it supports the
same options and drives the same animation loop. It can wrap a paragraph, list,
blockquote, code block, or rule. A tag embedded in the middle of a paragraph
renders its inner text without animation; use a container block when a partial
line needs an effect.

---

## Default typewriter

When Soul is animating, a text block with no content directive types itself in
one character at a time, exactly as if it were wrapped in `::: type` with its
default options (`cps=28`, `linger=3`). This applies to paragraphs, headings,
lists, blockquotes, and code blocks, so nothing appears fully formed.

Directives are the override layer. A content directive on the block replaces the
default typewriter; `pause` and `blink` still run before it. Under `--instant` or
automatic static mode, text prints whole as before.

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
| `chars` | *various* | One or more single-cell characters used for corruption noise |

---

### `erode`
A line arrives whole, holds, then dissolves into dust from many points at once. The line's width never changes while it goes. Works without colour.

```markdown
::: erode duration=1.2 hold=0.4 grain=·
I kept the light on for you.
:::

[erode:grain=.]The last thing I said was your name.[/erode]
```

| Option | Default | Description |
| --- | --- | --- |
| `duration` | `1.2` | Seconds for the line to dissolve |
| `hold` | `0.5` | Seconds to hold the whole line before eroding |
| `grain` | `·` | One or more single-cell grains cycled while eroding |

---

### `echo`
The line lands, then returns after it as weaker copies. Each return is dimmer and blended toward the theme's fade colour.

```markdown
::: echo times=2 gap=0.3 decay=0.5
I'm sorry.
:::

[echo:times=3]Hello?[/echo]
```

| Option | Default | Description |
| --- | --- | --- |
| `times` | `2` | Whole number of echoes, 1–12 |
| `gap` | `0.25` | Seconds between copies |
| `decay` | `0.5` | Strength multiplier per copy, 0–1 |

---

### `blink`
Visible silence: a mark waits on an empty line, breathing on and off for a while, then clears. It takes no content and prints nothing under `--instant`, like `pause`.

```markdown
::: blink duration=1.0 interval=0.4 mark=▌
:::
```

| Option | Default | Description |
| --- | --- | --- |
| `duration` | `1.0` | Seconds the mark stays |
| `interval` | `0.4` | Seconds between visible and erased states |
| `mark` | `▌` | One or more single-cell characters |

---

### `untype`
The inverse of `type`: the line appears, holds, then is taken back from the end one character at a time until only a mark is left. Works without colour.

```markdown
::: untype hold=0.6 cps=28 leave=…
I should have told you.
:::

[untype:leave=—]Never mind.[/untype]
```

| Option | Default | Description |
| --- | --- | --- |
| `hold` | `0.8` | Seconds to hold the full line before retracting |
| `cps` | `28` | Characters per second removed |
| `leave` | `…` | Single-cell characters left at the end; empty leaves nothing |

---

### `strike`
The line appears normally, then a line is drawn through it from left to right. The words stay readable, but they are denied. Uses the terminal's strikethrough attribute, so it works without colour.

```markdown
::: strike hold=0.6 duration=0.8
That was the last time.
:::
```

| Option | Default | Description |
| --- | --- | --- |
| `hold` | `0.6` | Seconds to hold the line before the strike starts |
| `duration` | `0.8` | Seconds for the strike to cross the line |

---

### `assemble`
Characters surface in scattered order from dust instead of resolving left to right. The same `seed` always produces the same order. Works without colour.

```markdown
::: assemble duration=1.0 seed=7 grain=·
The name came back to me.
:::
```

| Option | Default | Description |
| --- | --- | --- |
| `duration` | `1.0` | Seconds for the line to gather |
| `seed` | `0` | Whole-number seed for the scatter order |
| `grain` | `·` | One or more single-cell placeholder characters |

---

### `flash`
One or more hard reverse-video flashes, like a struck match, then the line settles. Use it rarely. It is a colour effect and falls back to static text under `mono`, `NO_COLOR`, pipes, and `--instant`.

```markdown
::: flash times=1 interval=0.16
You were never here.
:::
```

| Option | Default | Description |
| --- | --- | --- |
| `times` | `1` | Whole number of flashes, 1–12 |
| `interval` | `0.16` | Seconds per flash (half reversed, half normal) |

---

### `falter`
`type`, but uneven: hesitations after punctuation, occasional stops on spaces and ordinary characters, and a slower recovery. The same `seed` repeats the same hesitations.

```markdown
::: falter cps=14 hesitation=3 seed=3
I— I didn't mean to.
:::
```

| Option | Default | Description |
| --- | --- | --- |
| `cps` | `14` | Base characters per second |
| `hesitation` | `3.0` | Multiplier for pauses (at least 1.0) |
| `seed` | `0` | Whole-number seed for the hesitation pattern |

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

## Plugin Directives

Packages can add external directives in the `soul.directives` entry point group.
They use the same container and inline-tag syntax as the built-ins, participate
in option validation, and resolve through the same runtime registry. See
[plugins.md](plugins.md) for the full contract, failure handling, and an example.

---

## Rules and Limits

- Nesting directives is not supported; Soul reports an error instead of guessing.
- A text block with no content directive types itself in with the default `type` effect while animating, unless a story stage mark or an explicit content directive handles that block.
- A block may use one content directive (`fade`, `type`, `pulse`, `reveal`, `sweep`, `glitch`, `erode`, `echo`, `untype`, `strike`, `assemble`, `flash`, or `falter`). If several are given, the last one wins and a warning is printed. `pause` and `blink` precede any content on the block.
- Colour effects (`fade`, `pulse`, `reveal`, `sweep`, `glitch`, `flash`) render as ordinary static text under `--theme mono`, `NO_COLOR`, a non-terminal stdout, or `--instant`. Structural effects (`type`, `erode`, `echo`, `blink`, `untype`, `strike`, `assemble`, `falter`) still animate in `mono` because they do not depend on colour; all except `blink` print their original text unchanged under `--instant`.
- Inline Markdown (`**bold**`, `*italic*`, `` `code` ``, links) is preserved inside directives.
- Unknown directives produce a warning on stderr and render as ordinary text. Built-in directive names take precedence over external plugins.
- Directive arguments may be written as `name=value` or as a single positional value (for example `::: pause 2` or `[type:120]`).
