# modes/hardware.py

import serial
import time
from config import SERIAL_PORT, BAUD_RATE

arduino = None
last_state = None
new_data = False


def init_hardware():
    global arduino
    try:
        arduino = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
        time.sleep(2)
        arduino.flush()
        print(f"✅ Arduino connected on {SERIAL_PORT}")
    except Exception as e:
        print(f"❌ Arduino connection failed: {e}")
        exit(1)


def read_state():
    """Reads y/w/n decided by Arduino"""
    global last_state, new_data

    if arduino and arduino.in_waiting > 0:
        line = arduino.readline().decode("utf-8", errors="ignore").strip()
        print(f"📥 Arduino: {line}")

        if "Letter:" in line:
            try:
                state = line.split('"')[1]
            except:
                return None, None

            if state in ["y", "w", "n"]:
                last_state = state
                new_data = True

    return last_state, new_data

def reset_flag():
    global new_data
    new_data = False