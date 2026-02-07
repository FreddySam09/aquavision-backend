# state.py

auv_state = {
    "x": 0, "y": 0, "z": 0,
    "speed": 0.1,
    "battery": 100,

    "plastic_detected": False,
    "plastic_collection": False,
    "fishes_detected": 0,

    "direction": 180,
    "distance_traveled": 0,
    "distance_since_last_detection": 0,

    "health_status": {
        "motor": 100,
        "sensors": 100,
        "camera": 100,
        "thrusters": 100,
    }
}
