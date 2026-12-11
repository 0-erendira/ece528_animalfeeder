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
REQUIRED_FRAMES = 5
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
