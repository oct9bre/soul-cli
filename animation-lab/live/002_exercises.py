# Exercise 2: The Loading Bar
# ===========================

# Goal: Build a growing progress bar on a single line.

# Run a loop 10 times (range(1, 11)).

# On each step, add one block character █ to a string.

# Step 1: █

# Step 2: ██

# Step 3: ███ ... up to 10.

# Pause for 0.2 seconds on each frame.

import time 
from rich.live import Live


with Live("",refresh_per_second= 20) as live:
    for i in range (0,10):
        time.sleep(0.2)
        live.update("█"*i)

