# services/health.py
import random
from state import auv_state

health_status = auv_state["health_status"]

def degrade_numbers_only(health_status):
    for comp in health_status:
        if comp == "sensors":
            decay = random.uniform(0.5, 1.5)
        else:
            decay = random.uniform(0.05, 0.2)

        health_status[comp] = max(0, health_status[comp] - decay)

    for comp, val in auv_state["health_status"].items():
        if val > 70:
            health_status[comp] = "good"
        elif val > 50:
            health_status[comp] = "warning"
        else:
            health_status[comp] = "critical"
