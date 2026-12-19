# Privacy and safety

Soul is a local reading tool.

- It **does not** make network requests.
- It **does not** collect telemetry, analytics, or usage data.
- It **does not** check for updates.
- It **does not** write files. It reads the file you name and writes to stdout and
  stderr only.
- It does not persist the document, its path, or any part of its content anywhere.

## What it reads

Only the file passed on the command line. When the argument is `-`, Soul reads
standard input instead.

## What it writes

Rendered text on stdout and diagnostics on stderr. In animated mode it uses terminal
control sequences (cursor return, clearing the current line for retracting effects,
colour and attribute changes, and cursor hide/restore) on stdout to repaint effect
lines in place and keep the cursor from blinking during playback. A typewriter line
is only ever appended to; it is never erased or repainted. When stdout is not a
terminal, those sequences are never emitted unless `--animate` explicitly forces
playback.

## Interrupting

`Ctrl-C` restores a clean terminal state and exits with code `130`. The cursor is
hidden only while a document is animating and is restored when playback finishes or
is interrupted.

## Untrusted input

Markdown is rendered as text, not as HTML or code. Raw HTML is not passed through.
Control characters, including ANSI escape sequences, are stripped before rendering,
so a document cannot clear the screen or move the cursor. Directive arguments are
validated; unknown directives degrade to text. A document can make Soul slow (long
`pause` values, low `cps`), but cannot make it execute anything.
