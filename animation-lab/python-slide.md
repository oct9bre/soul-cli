---
theme: charm
title: Python Slide Exec Test
author: Omar
date: 2026-09-09
preprocessors:
  python: python3
---

# Interactive Python Test

Press `Page Down` or `Right Arrow` to navigate.

---

## 1. Python Execution Test

Press `ctrl+e` to execute this block:

```python
data = [10, 20, 30, 40, 50]
avg = sum(data) / len(data)

print(f"Data points: {data}")
print(f"Calculated average: {avg}")
```
---

## 2. Dynamic Output Example

Press `ctrl+e` to test another block:

```python exec="python3"
import platform

print(f"Running on: {platform.system()} {platform.release()}")
print("Execution test successful!")
```

---

## Done!
