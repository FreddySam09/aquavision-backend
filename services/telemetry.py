# services/telemetry.py

from models import db, Telemetry
from state import auv_state

def save_telemetry():
    t = Telemetry(
        x=auv_state["x"],
        y=auv_state["y"],
        z=auv_state["z"],
        battery=auv_state["battery"],
        plastic=auv_state["plastic_detected"],
        fishes=auv_state["fishes_detected"],
        temperature=auv_state.get("temperature"),
        turbidity=auv_state.get("turbidity"),
    )
    db.session.add(t)
    db.session.commit()
