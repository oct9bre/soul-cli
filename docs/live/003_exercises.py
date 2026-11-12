# Exercise 3: The Loading Spinner
# ===============================

# Goal: Make a spinning character indicator.

# Create a list of frames: frames = ["|", "/", "-", "\\"]

# Loop through the list 3 times (use a nested loop or range(12) with modulo %).

# On each iteration, update Live with the current frame symbol.

# Pause for 0.1 seconds per frame so it spins smoothly.

import time 

from rich.live import Live

frames = ["|", "/", "-", "\\"]
limit = 3


with Live(frames[0],refresh_per_second=10)as live:
    for i in range (12):
        time.sleep(0.1)
        live.update(frames[i % len(frames)])



    
