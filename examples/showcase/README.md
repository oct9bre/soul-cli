# Showcase

Nine pieces that exercise every directive and every option: both argument
syntaxes, named and hex colours at both ends of a fade, the slow and fast limits,
the light theme, the colour effects, the departure and gesture effects, and the
graceful-degradation paths.

They are ordinary Markdown. If you paste one into a strict renderer the `:::`
fences become literal text, but the prose still reads.

## Run them

From the repository root:

```bash
soul examples/showcase/01-the-cartographers-last-night.md
```

All nine, back to back (about 110 seconds at normal speed):

```bash
for f in examples/showcase/0*.md; do soul "$f"; done
```

Useful variations:

```bash
soul examples/showcase/05-lullaby.md --speed 4      # 34s becomes ~9s
soul examples/showcase/06-daylight.md --theme light # required for this one
soul examples/showcase/04-field-notes.md --width 40 # watch the wrapping
soul examples/showcase/01-the-cartographers-last-night.md --fps 60
soul examples/showcase/08-afterimage.md --speed 2          # the colour effects, faster
soul examples/showcase/08-afterimage.md --theme mono       # static fallback
soul examples/showcase/09-gestures.md --speed 2            # the gesture effects, faster
soul examples/showcase/02-spectrum.md --instant     # plain text comparison
```

## What each file proves

| File | Focus | ~Time at 1× |
| --- | --- | --- |
| `01-the-cartographers-last-night.md` | `fade duration=` + hex `from=`, default `fade`, `type cps=` + `linger`, `pause` positional and `duration=`, quote inside a fade, multi-line prose | 12s |
| `02-spectrum.md` | `fade from=` with named colours: `red`, `orange1`, `yellow`, `spring_green1`, `cyan`, `deep_sky_blue1`, `purple` | 8s |
| `03-deep-field-transmission.md` | positional durations (`fade 0.15`, `type 120`), `pause 0`, fast and slow `cps`, `linger=1`, list/code/rule inside a fade, deep-blue origin | 13s |
| `04-field-notes.md` | plain Markdown coverage: headings, unordered and ordered lists, quote, inline styles, link, code block, rule, wrapping; effects interleaved with static text | 5s |
| `05-lullaby.md` | the slow limit: `fade duration=4`, `duration=3`, `cps=6`, `linger=6`, `pause 4` | 34s |
| `06-daylight.md` | a light terminal: `--theme light`, near-white `from=#f7f7f7` and `#eeeeee` | 8s |
| `07-edge-cases.md` | graceful degradation: unknown directive, unknown option, default pause, default type, `pause 0`, `linger=1`, inline styles under the typewriter, hard break, long word, unclosed fence | 8s |
| `08-afterimage.md` | the colour effects: `fade to=` named and hex, `pulse` default and `beats=2`, `reveal` default and `mask=+`, `sweep` default and a coloured band, `glitch` with `chars=` | 10s |
| `09-gestures.md` | the gesture effects: `erode` with `hold` and `grain`, `echo` with `times`/`gap`/`decay`, `blink` with `interval`/`mark`, `untype` with `cps`/`leave`, `strike`, `assemble` with `seed`, `flash`, and `falter` with `seed` | 10s |

`fade` animates one wrapped line at a time. A three-line paragraph with
`duration=4` therefore takes twelve seconds — that is why the lullaby is long.

## Option coverage

| Directive | Option | Values used | Files |
| --- | --- | --- | --- |
| `fade` | default `duration` (0.6) and default `from` | — | `01` |
| `fade` | `duration=` | 0.3 – 4.0 | `01` `03` `04` `05` `06` |
| `fade` | positional duration | `0.15` | `03` |
| `fade` | `from=` hex | `#0b1020` `#3a0d0d` `#001a33` `#101010` `#1a1208` `#f7f7f7` `#eeeeee` | `01` `03` `05` `06` |
| `fade` | `from=` name | 7 named colours | `02` |
| `fade` | `to=` name | `grey70` | `08` |
| `fade` | `to=` hex | `#3a3a3a` | `08` |
| `type` | default `cps` (28) | — | `07` |
| `type` | `cps=` | 6 – 90 | `01` `02` `03` `04` `05` `06` |
| `type` | positional `cps` | `120` | `03` |
| `type` | `linger=` | 1, 4, 5, 6 | `01` `02` `03` `04` `05` `07` |
| `pulse` | default `duration` (1.2) and `beats` (1) | — | `08` |
| `pulse` | `duration=` / `beats=` | `duration=1.0`, `beats=2` | `08` |
| `pulse` | `colour=` | `cyan`, `orange1` | `08` |
| `reveal` | default `duration` (0.9) and `mask` (`░`) | — | `08` |
| `reveal` | `duration=` | `0.8` | `08` |
| `reveal` | `mask=` | `+` | `08` |
| `sweep` | default `duration` (0.9) and `colour` | — | `08` |
| `sweep` | `duration=` | `1.0` | `08` |
| `sweep` | `colour=` | `deep_sky_blue1` | `08` |
| `glitch` | `duration=` / `intensity=` / `chars=` | `0.8`, `0.3`, `*^?` | `08` |
| `erode` | `duration=` / `hold=` / `grain=` | `1.2`, `0.4`, `·` | `09` |
| `echo` | `times=` / `gap=` / `decay=` | `2`, `0.3`, `0.5` | `09` |
| `blink` | `duration=` / `interval=` / `mark=` | `0.8`, `0.4`, `▌` | `09` |
| `untype` | `hold=` / `cps=` / `leave=` | `0.6`, `32`, `…` | `09` |
| `strike` | `hold=` / `duration=` | `0.4`, `0.8` | `09` |
| `assemble` | `duration=` / `seed=` / `grain=` | `1.0`, `7`, `·` | `09` |
| `flash` | `times=` / `interval=` | `1`, `0.16` | `09` |
| `falter` | `cps=` / `hesitation=` / `seed=` | `14`, `3`, `3` | `09` |
| `pause` | default (0.8) | — | `07` |
| `pause` | positional | 0, 1, 1.2, 4 | `01` `03` `05` `07` |
| `pause` | `duration=` | 0.4, 0.6, 0.8 | `01` `03` `04` `06` |

## CLI coverage

| Option | Where to notice it |
| --- | --- |
| `--speed` | `01 --speed 0.25` slows the fades without lowering the frame rate; `05 --speed 4` makes the lullaby readable |
| `--fps` | `01 --fps 60` doubles the fade samples |
| `--width` | `04 --width 40` folds the long paragraph; each folded line is a separate unit |
| `--theme light` | `06` is written for it; near-white fade origins |
| `--theme mono` | `02 --theme mono` turns every fade into static text by design (no colour, no gradient) |
| `--instant` | any file; byte-for-byte static output, useful for diffing |
| `--animate` | forces frames even when stdout is a pipe |
| `-` | `cat examples/showcase/02-spectrum.md \| soul -` |

## Edge-case warnings

`07-edge-cases.md` is the only file that writes to stderr, and it exits `0`:

```
soul: warning: unknown directive '::: sparkle'; rendering it as text
soul: warning: directive '::: fade': unknown option 'glow' ignored (known: duration, from, to)
```

Unknown directives render their words as a paragraph (including the literal
`:::` markers, since that is what the text now is). Unknown options are ignored
and the effect still runs. An unclosed fence is closed at end of file.

## Colour names

`from=`, `to=`, and `colour=` accept an ANSI colour name or a hex triple. The
named palette is Rich's 256-colour set, so use `orange1` rather than `orange`, and
`deep_sky_blue1` rather than `navy`. When in doubt, use hex: `from=#001a33`.
