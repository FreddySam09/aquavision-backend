# modes/simulation.py
import random

def get_state():
    r = random.random()

    if r < 0.33:
        return "n", 0
    elif r < 0.66:
        return "y", 0
    else:
        return "w", 1
