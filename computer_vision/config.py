from pathlib import Path

# Project directory
ROOT = Path(__file__).resolve().parent.parent

# Computer vision settings
MODEL_PATH = ROOT / "models" / "animal_detector_v1.pt"

IMAGE_SIZE = 640
DEVICE = "cpu"

CONFIDENCE_THRESHOLDS = {
    "turtle": 0.85,
    "squirrel": 0.67
}

# Camera settings
CAMERA_INDEX = 0

# Feeding settings
REQUIRED_FRAMES = 3
ABSENCE_FRAMES = 5

FEEDING_COOLDOWNS = {
    "turtle": 30,
    "squirrel": 30
}

# Animal-to-servo mapping
SERVO_MAPPING = {
    "turtle": 1,
    "squirrel": 2
}

# Servo simulation settings
DISPENSE_DURATION = 2.0

SERVO_PWM_FREQUENCY = 50

SERVO_STOP_PULSE = 1500
SERVO_RUN_PULSE = 1700

# Feeding zone settings
ROI_ENABLED = True

FEEDING_ZONE = {
    "x_min": 0.10,
    "y_min": 0.15,
    "x_max": 0.90,
    "y_max": 0.95
}

# Event logging settings
LOGGING_ENABLED = True

LOG_DIR = ROOT / "logs"

LOG_FILE = LOG_DIR / "feeding_events.csv"

SYSTEM_MODE = "mock_serial"

# Serial communication settings
SERIAL_PORT = "loop://"

SERIAL_BAUD_RATE = 115200

SERIAL_TIMEOUT = 0.1

SERIAL_WRITE_TIMEOUT = 1.0

# Communication timeout settings
ACK_TIMEOUT = 1.0

COMPLETION_TIMEOUT = DISPENSE_DURATION + 3.0