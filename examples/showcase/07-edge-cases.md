# Edge Cases

Soul never drops your words because it could not understand a line. This file
walks the graceful-degradation paths. Some of them print warnings on stderr by
design; that is the point.

## Unknown directive

::: sparkle
These words must survive. The directive does not.
:::

## Unknown option

::: fade glow=yes duration=0.4
The unknown option is ignored and reported; the fade still runs.
:::

## Pause that holds text

::: pause 1
The wait comes first. Then this line appears, statically.
:::

## Empty block

::: fade
:::

## Zero-length pause

::: pause 0
:::

## Default pause

::: pause
:::

Nothing follows for eight tenths of a second, the default.

## Default type

::: type
Twenty-eight characters a second, the default pace.
:::

## Minimum linger

::: type cps=40 linger=1
Punctuation gets no extra weight here. It simply arrives.
:::

## Inline styles under the typewriter

::: type cps=40
**Bold** and *italic* and `code` arrive character by character.
:::

## Hard break and a very long word

A hard break follows this line\
and continues here.

Supercalifragilisticexpialidocious-antidisestablishmentarianism-pneumonoultramicroscopicsilicovolcanoconiosis

## Unclosed fence at end of file

The container is closed for you at the end of the document.

::: fade
No closing fence follows this paragraph.
