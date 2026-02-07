# app.py

import eventlet
eventlet.monkey_patch()

from flask import Flask, request
from flask_socketio import SocketIO
from flask_cors import CORS

import math
import random

from config import MODE, DATABASE_URI, SECRET_KEY
from state import auv_state

from models import db, AUV
from services.telemetry import save_telemetry
from services.hotspots import update_hotspot
from services.auth import role_required
from services.health import degrade_numbers_only

from modes.simulation import get_state as sim_state
from modes.hardware import init_hardware, read_state, reset_flag
from api.pairing import pairing_api


# =========================================================
# FLASK + DB SETUP
# =========================================================
app = Flask(__name__)
app.config["SECRET_KEY"] = SECRET_KEY
app.config["SQLALCHEMY_DATABASE_URI"] = DATABASE_URI
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*", async_mode="eventlet")
app.register_blueprint(pairing_api, url_prefix="/api")


# =========================================================
# INITIALIZE DATABASE CONTENT
# =========================================================
with app.app_context():
    db.create_all()

    # Ensure one mock AUV exists
    if not AUV.query.first():
        db.session.add(AUV(name="Primary AUV"))
        db.session.commit()

# =========================================================
# CONSTANTS
# =========================================================
TURN_INTERVAL = random.randint(10, 15)
TURN_ANGLE = 90

DISTANCE_PER_CHECK = 1
WAIT_DURATION = 5

# =========================================================
# INIT HARDWARE IF NEEDED
# =========================================================
if MODE == "hardware":
    init_hardware()

# =========================================================
# MAIN AUV LOOP (CORE LOGIC UNCHANGED)
# =========================================================
def simulate_auv_movement():
    global TURN_INTERVAL

    print(f"🚀 AUV running in {MODE.upper()} mode")

    # 🔑 PUSH APPLICATION CONTEXT FOR DB ACCESS
    with app.app_context():
        while True:
            # ---------------- MOVEMENT ----------------
            if not auv_state["plastic_collection"]:
                angle = math.radians(auv_state["direction"])
                auv_state["x"] += math.sin(angle) * auv_state["speed"]
                auv_state["z"] += math.cos(angle) * auv_state["speed"]

                auv_state["distance_traveled"] += auv_state["speed"]
                auv_state["distance_since_last_detection"] += auv_state["speed"]

                auv_state["y"] += 0.1 if random.random() > 0.5 else -0.1
                auv_state["battery"] = max(0, auv_state["battery"] - 0.02)

            # ---------------- DETECTION ----------------
            if auv_state["distance_since_last_detection"] >= DISTANCE_PER_CHECK:
                auv_state["distance_since_last_detection"] = 0
                print("⏸ Waiting for detection...")

                if MODE == "simulation":
                    state, fish = sim_state()
                else:
                    state = None
                    while state is None:
                        state, ready = read_state()
                        socketio.sleep(0.2)

                    reset_flag()
                    fish = 1 if state == "w" else 0

                print(f"✅ State received: {state}")

                # ---------------- STATE UPDATE ----------------
                if state == "y":
                    auv_state["plastic_detected"] = True
                    auv_state["fishes_detected"] = 0
                elif state == "w":
                    auv_state["plastic_detected"] = True
                    auv_state["fishes_detected"] = 1
                else:
                    auv_state["plastic_detected"] = False
                    auv_state["fishes_detected"] = 0

                socketio.emit("auv_update", auv_state)

                # ✅ DB SAFE NOW
                save_telemetry()

                if state in ["y", "w"]:
                    update_hotspot(auv_state["x"], auv_state["z"])

                # ---------------- COLLECTION LOGIC ----------------
                if state == "y":
                    auv_state["plastic_collection"] = True
                    for _ in range(7):
                        auv_state["battery"] = max(0, auv_state["battery"] - 0.2)
                        socketio.emit("auv_update", auv_state)
                        socketio.sleep(1)

                    auv_state["plastic_collection"] = False
                    auv_state["plastic_detected"] = False

                elif state == "w":
                    for _ in range(WAIT_DURATION):
                        socketio.emit("auv_update", auv_state)
                        socketio.sleep(1)

                    auv_state["plastic_collection"] = True
                    for _ in range(7):
                        auv_state["battery"] = max(0, auv_state["battery"] - 0.2)
                        socketio.emit("auv_update", auv_state)
                        socketio.sleep(1)

                    auv_state["plastic_collection"] = False
                    auv_state["plastic_detected"] = False

            # ---------------- TURNING ----------------
            if auv_state["distance_traveled"] >= TURN_INTERVAL:
                auv_state["direction"] += TURN_ANGLE
                auv_state["distance_traveled"] = 0
                TURN_INTERVAL = random.randint(10, 15)

            socketio.emit("auv_update", auv_state)
            socketio.sleep(1)

# =========================================================
# HEALTH TASK (NUMERIC ONLY)
# =========================================================
def health_task():
    while True:
        degrade_numbers_only(auv_state["health_status"])
        socketio.emit("auv_update", auv_state)
        socketio.sleep(5)

socketio.start_background_task(health_task)

# =========================================================
# ROLE-BASED API EXAMPLES
# =========================================================
@app.get("/api/admin/telemetry")
@role_required("admin")
def admin_view_telemetry():
    from models import Telemetry
    return {
        "count": Telemetry.query.count()
    }

@app.get("/api/operator/status")
@role_required("operator", "admin")
def operator_status():
    return auv_state

@app.get("/api/viewer/dashboard")
@role_required("viewer", "operator", "admin")
def viewer_dashboard():
    return auv_state

# =========================================================
# BASIC ROUTE
# =========================================================
@app.route("/")
def index():
    return f"""
    ✅ AUV Server Running<br>
    Mode: {MODE}<br>
    State: {auv_state}
    """

# =========================================================
# MAIN
# =========================================================
if __name__ == "__main__":
    socketio.start_background_task(simulate_auv_movement)
    socketio.run(app, host="0.0.0.0", port=5000, debug=False)
