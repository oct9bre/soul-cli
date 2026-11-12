# Field Notes

Ordinary prose still behaves. **Bold**, *italic*, `inline code`, and a
[link](https://example.com) all survive. This paragraph is deliberately long so
that `--width 40` folds it into several lines and the renderer has to animate
each one in turn.

## Unordered

- first
- second with `code`
- third

## Ordered

1. first
2. second
3. third

> A quote keeps its gutter.
> Two lines, one thought.

[type:cps=90]2026-11-12 02:14:07  ok  renderer  90 cps[/type]

[fade:duration=0.5]The rule below lives inside the same fenced block, so it fades too.[/fade]

[fade:duration=0.4]---[/fade]

## Code

```python
def soften(text, steps=30):
    for step in range(steps):
        yield blend(text, step / steps)
```

::: pause 0.6
:::

[type:cps=24;linger=4]Inline styles inside a directive: **still bold**, *still italic*, `still code`.[/type]
