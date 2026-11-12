# Changelog

## 0.1.1

- `--speed` now changes how long an effect lasts without lowering its frame rate;
  slowing playback adds frames instead of making the fade step.
- Fade frames no longer erase the line before drawing it, removing a blank-frame
  flash on every update.
- `mono` renders `fade` as static text instead of a two-frame `dim` blink.

## 0.1.0

First working release.

- `soul FILE` renders Markdown in the terminal with pacing.
- Three directives: `fade`, `type`, and `pause`, written as `:::` fenced divs.
- Themes: `dark`, `light`, `mono`.
- Automatic static output for pipes, `NO_COLOR`, `TERM=dumb`, and `--instant`.
- `--speed`, `--fps`, `--width`, `--version`.
- Clean `Ctrl-C` handling and explicit exit codes.
