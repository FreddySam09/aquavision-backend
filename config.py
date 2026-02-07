# config.py

def select_mode():
    print("\nSelect mode:")
    print("1. Hardware (Arduino decides y/w/n)")
    print("2. Simulation (Flask generates y/w/n)")
    choice = input("Enter choice (1/2): ").strip()

    if choice == "1":
        return "hardware"
    elif choice == "2":
        return "simulation"
    else:
        print("❌ Invalid choice")
        exit(1)

MODE = select_mode()

SERIAL_PORT = "COM8"
BAUD_RATE = 9600

DATABASE_URI = "sqlite:///auv.db"
SECRET_KEY = "super-secret-key"
