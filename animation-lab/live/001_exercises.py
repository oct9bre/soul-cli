# Exercise 1: The Countdown Timer
# ================================

# Goal: Create a 5-second countdown timer.
# Start at 5 and count down to 0.
# Pause for 1 second between each number using time.sleep(1).
# When it reaches 0, update the text to say "[bold green]LIFTOFF! [/bold green]".

import time
from rich.live import Live

with Live("Start Countdown...",refresh_per_second = 1) as live:
    for i in range (5,-1,-1):
        time.sleep(1)
        if i == 0:
            live.update(f'[bold green]LIFTOFF! [/bold green]')
        else:
            live.update(f'Count {i}')
        


