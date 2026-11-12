# Soul

**A terminal reader that gives Markdown pacing and atmosphere.**

Most renderers ask *"how should this text look?"* Soul asks *"how should this text feel?"*
It reads a Markdown file and reveals it at a human pace: a sentence can arrive slowly,
a line can resolve out of the dark, and silence can be part of the page.

```
soul letter.md
```

Soul is for journals, letters, memories, and stories — writing where the pauses matter
as much as the words.

## Install

From a checkout:

```bash
pip install .
```

The distribution is named `soul-cli`, so `pip install soul-cli` will work once
0.1.0 is published to PyPI. Requires Python 3.10+.

## Quick start

Create `letter.md`:

```markdown
# The last light

::: fade
I kept the porch light on for a week.
:::

::: type
I told myself it was for you.
:::

::: pause 2
:::

The bulb burned out on Sunday.
```

Read it:

```bash
soul letter.md
```

Press `Ctrl-C` to stop at any time. Your terminal is left clean.

## Examples

- `examples/letter.md` — the short demo above.
- `examples/showcase/` — eight pieces that exercise every directive and option:
  a named-colour spectrum, a slow transmission, a Markdown stress test, a
  deliberately slow lullaby, a light-terminal piece, the edge cases, and the new
  colour effects. Start with [examples/showcase/README.md](examples/showcase/README.md).

## Directives

Soul adds six directives, written as Pandoc-style fenced divs:

| Directive | Effect | Options |
| --- | --- | --- |
| `::: fade` | The line resolves from one colour to another | `duration` (seconds, default `0.6`), `from` (starting colour), `to` (settling colour) |
| `::: type` | Characters arrive one at a time | `cps` (characters/second, default `28`), `linger` (punctuation pause multiplier, default `3`) |
| `::: pulse` | The line breathes toward a highlight colour and settles | `duration` (default `1.2`), `beats` (whole number, default `1`), `colour` (peak colour) |
| `::: reveal` | A mask resolves into the real words, left to right | `duration` (default `0.9`), `mask` (placeholder characters, default `░`) |
| `::: sweep` | One soft band of light crosses an already visible line | `duration` (default `0.9`), `colour` (highlight colour) |
| `::: pause` | Silence; no content | `duration` (seconds, default `0.8`) |

```markdown
::: fade duration=1.2
Some things take longer to surface.
:::

::: pause 1.5
:::
```

Unknown directives are reported on stderr and rendered as ordinary text. Soul never
drops your words because it did not understand one line.

## Options

```
soul [OPTIONS] FILE

  --instant / --animate     Force static or animated output
  -t, --theme [dark|light|mono]
  -s, --speed FLOAT         Playback multiplier (slower = more frames)
  --fps INTEGER             Animation frame rate (default 30)
  -w, --width INTEGER       Override the detected terminal width
  --version
```

Use `-` as `FILE` to read standard input.

## When Soul stays still

Animation is disabled automatically when it would be unhelpful or unwanted:

- output is not a terminal (pipes, files, CI)
- `NO_COLOR` is set
- `TERM=dumb`
- `--instant` is passed

`--animate` forces playback even when piped.

```
soul letter.md > letter.txt      # plain text, no escape codes
soul letter.md --speed 3         # a fast read
soul letter.md --theme light     # light terminal background
```

## Documentation

- [Commands and exit codes](docs/commands.md)
- [Directive reference](docs/directives.md)
- [Privacy and safety](docs/privacy.md)

## Status

Soul is at **0.2.0**: a reading renderer, not a general animation SDK. The effect
layer is deliberately small so it can be extracted into a public API later, once
real documents have shown what it needs.

Known limitations:

- The colour effects look best on a truecolor terminal whose background matches the
  selected theme (`dark` by default). Without truecolor they fall back to coarse
  steps.
- `--theme mono` renders `fade`, `pulse`, `reveal`, and `sweep` as ordinary text:
  with no colour there is no gradient, and a two-frame `dim` swap reads as a blink.
- Effects animate one visual line at a time. A very long paragraph is revealed line
  by line rather than as one block.
- Resizing the terminal mid-animation applies from the next block.
- `::: fade` fences render as literal text on GitHub and other strict Markdown
  renderers. The prose remains readable; only the effect is lost.

## Philosophy

Ink writes. Echo remembers. Soul shows. Pulse connects.

> "Words tell the story. Soul tells you how it felt."

See [VISION.md](VISION.md) for the full idea and [DESIGN.md](DESIGN.md) for the
architecture.

## License

MIT
