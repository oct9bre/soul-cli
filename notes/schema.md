# Schema

```
                 SOUL
                  │
          ┌───────┴───────┐
          │               │
       Renderer       Animation
          │               │
       terminal       timeline
          │               │
          └───────┬───────┘
                  │
                FRAME
                  ↓
              TERMINAL
```

```
frame 1 ──→ frame 2 ──→ frame 3 ──→ frame 4
   ↓           ↓           ↓           ↓
 terminal    terminal    terminal    terminal
```

```
              SOUL
               │
        ┌──────┴──────┐
        │             │
    Animation       Renderer
      engine          │
        │            Rich
        │             │
        ▼             ▼
   "what frame?"  "draw frame"
```
