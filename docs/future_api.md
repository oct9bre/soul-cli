BRO 😭 okay, now we're designing **Soul's future API**, not just an animation demo.

Since you already think in CSS, I'd make the API feel **declarative and chainable**. Something like:

### Basic

```python
from soul import Soul

soul = Soul()

soul.text("Hello, Omar").show()
```

Then animation:

```python
soul.text("Hello, Omar").fade_in(1.0)
```

```python
soul.text("Hello, Omar").fade_out(0.5)
```

```python
soul.text("Hello, Omar").slide_in(
    direction="left",
    duration=0.8
)
```

---

### Chaining effects

This is where it starts becoming beautiful:

```python
soul.text("SOUL") \
    .fade_in(0.8) \
    .hold(1) \
    .slide_up(0.5) \
    .fade_out(0.8)
```

Which conceptually becomes:

```text
fade in
   ↓
hold
   ↓
slide up
   ↓
fade out
```

---

### CSS-like easing

```python
soul.text("SOUL").fade_in(
    duration=1,
    easing="ease_out"
)
```

Or eventually:

```python
from soul import easing

soul.text("SOUL").fade_in(
    duration=1,
    easing=easing.ease_out_cubic
)
```

And because you know CSS, you could have:

```python
easing.linear
easing.ease_in
easing.ease_out
easing.ease_in_out
easing.cubic_bezier(...)
```

👀

---

### Position

Imagine Soul has a terminal canvas:

```python
soul.text("SOUL") \
    .at(x=20, y=5) \
    .show()
```

Then:

```python
soul.text("SOUL") \
    .at(x=0, y=5) \
    .move_to(x=20, y=5, duration=1)
```

So:

```text
SOUL
              SOUL
                        SOUL
                              SOUL
```

**without leaving a trail.**

---

### Different effects

```python
soul.text("SOUL").typewriter(1.5)
```

```python
soul.text("SOUL").dissolve(1)
```

```python
soul.text("SOUL").shake(
    intensity=2,
    duration=0.4
)
```

```python
soul.text("SOUL").pulse(
    duration=1,
    repeat=3
)
```

```python
soul.text("SOUL").blink(
    interval=0.3,
    repeat=5
)
```

---

### Combining things

Imagine:

```python
title = (
    soul.text("SOUL")
        .center()
        .fade_in(1)
        .slide_up(0.5)
)

subtitle = (
    soul.text("memory lives here")
        .center()
        .fade_in(1)
)
```

Then:

```python
soul.play(title)
soul.play(subtitle)
```

Or simultaneously:

```python
soul.parallel(
    title,
    subtitle
)
```

So you could create an entire intro:

```python
soul.sequence(
    soul.text("SOUL").fade_in(1),
    soul.text("remember").typewriter(1),
    soul.text("what was written").fade_in(0.8),
)
```

---

## And then the REALLY interesting API

You could expose an actual **timeline**, very much like CSS animations:

```python
scene = soul.scene()

scene.add(
    soul.text("SOUL")
        .at(20, 5)
        .animate("opacity", 0, 1, duration=1)
)

scene.add(
    soul.text("memory")
        .at(20, 7)
        .animate("opacity", 0, 1, duration=1)
        .delay(0.5)
)

scene.play()
```

Now Soul isn't merely:

> "a CLI with some animations."

It's becoming a **terminal rendering/animation engine**.

And I'd keep one principle in mind while designing it:

> **The user describes WHAT should happen. Soul figures out the frames.**

So eventually you write:

```python
soul.fade_in("Welcome back")
```

and Soul internally handles:

```text
time
 ↓
progress
 ↓
easing
 ↓
properties
 ↓
frame
 ↓
renderer
 ↓
terminal
```

That's the architecture I'd aim toward.

And honestly, **don't implement all of this now**. 😂

Start with just:

```python
text("SOUL").fade_in(1)
```

Then:

```python
text("SOUL").move_to(...)
```

Then chaining.

Then easing.

Then sequences.

You're basically going to build **CSS for the terminal**, one primitive at a time.

