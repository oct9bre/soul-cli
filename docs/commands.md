# Commands

## `soul FILE`

Reads a Markdown file and renders it with pacing.

```bash
soul letter.md
cat letter.md | soul -
```

| Option | Default | Description |
| --- | --- | --- |
| `--instant` / `--animate` | auto | Force static output, or force animation even when piped |
| `-t, --theme [dark\|light\|mono]` | `dark` | Colour palette and fade origin |
| `-s, --speed FLOAT` | `1.0` (or front-matter `tempo`) | Playback multiplier; `2.0` is twice as fast. Slowing playback adds frames, so the fade stays smooth |
| `--fps INTEGER` | `30` | Animation frame rate |
| `-w, --width INTEGER` | detected | Wrap width override |
| `--version` | — | Print the version and exit |

`--speed` accepts `0.1`–`20.0`, `--fps` accepts `1`–`120`, and `--width` accepts
`20`–`500`. Values outside those ranges are rejected by the argument parser.

`--speed` changes how long an effect lasts, not how smoothly it is drawn. A fade
at `--speed 0.25` runs four times longer but still updates at `--fps`, so slowing
playback adds frames rather than making the animation step.

## Story defaults

A story can set `theme` and `tempo` in its front matter (see
[story.md](story.md)). When the command line supplies `--theme` or `--speed`, the
command line wins. An unknown theme in front matter is a warning, not an error.

## Streams

- Rendered document lines go to **stdout**.
- Warnings and errors go to **stderr**.
- `--version` and `--help` write to **stdout**.

## Exit codes

| Code | Meaning |
| --- | --- |
| `0` | Success, including unknown-directive warnings and a closed output pipe |
| `1` | Runtime error: missing, unreadable, or undecodable file; invalid markup |
| `2` | Usage error: unknown option, missing argument, out-of-range value |
| `130` | Interrupted with `Ctrl-C` |

## Automatic static mode

Animation is skipped when output is not a terminal, when `NO_COLOR` is set, when
`TERM=dumb`, or when `--instant` is passed. In that mode Soul emits plain text with
no escape codes, so redirection is safe:

```bash
soul letter.md > letter.txt
soul letter.md | less -R
```
