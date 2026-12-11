
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(
    0,
    str(ROOT / "computer_vision")
)

from virtual_servo import VirtualServoController

from config import (
    DISPENSE_DURATION,
    SERVO_STOP_PULSE,
    SERVO_RUN_PULSE
)


class TestVirtualServo(unittest.TestCase):

    def setUp(self):

        self.servos = VirtualServoController()

    # TEST 1: Initial state
    def test_initial_state(self):

        self.assertFalse(
            self.servos.is_running(1)
        )

        self.assertFalse(
            self.servos.is_running(2)
        )

        self.assertEqual(
            self.servos.pulse_widths[1],
            SERVO_STOP_PULSE
        )

    # TEST 2: Start Servo 1
    def test_start_servo(self):

        self.servos.dispense(1, now=0)

        self.assertTrue(
            self.servos.is_running(1)
        )

        self.assertEqual(
            self.servos.pulse_widths[1],
            SERVO_RUN_PULSE
        )

    # TEST 3: Automatic stopping
    def test_automatic_stop(self):

        self.servos.dispense(1, now=0)

        self.servos.update(
            now=DISPENSE_DURATION / 2
        )

        self.assertTrue(
            self.servos.is_running(1)
        )

        self.servos.update(
            now=DISPENSE_DURATION
        )

        self.assertFalse(
            self.servos.is_running(1)
        )

        self.assertEqual(
            self.servos.pulse_widths[1],
            SERVO_STOP_PULSE
        )

    # TEST 4: Prevent duplicate activation
    def test_duplicate_activation(self):

        self.assertTrue(
            self.servos.dispense(1, now=0)
        )

        self.assertFalse(
            self.servos.dispense(1, now=0.5)
        )

        self.assertEqual(
            self.servos.dispense_counts[1],
            1
        )

    # TEST 5: Independent motor operation
    def test_independent_servos(self):

        self.servos.dispense(1, now=0)
        self.servos.dispense(2, now=1)

        self.assertTrue(
            self.servos.is_running(1)
        )

        self.assertTrue(
            self.servos.is_running(2)
        )

        self.servos.update(
            now=DISPENSE_DURATION
        )

        self.assertFalse(
            self.servos.is_running(1)
        )

        self.assertTrue(
            self.servos.is_running(2)
        )

        self.servos.update(
            now=1 + DISPENSE_DURATION
        )

        self.assertFalse(
            self.servos.is_running(2)
        )

    # TEST 6: Stop all motors
    def test_stop_all(self):

        self.servos.dispense(1, now=0)
        self.servos.dispense(2, now=0)

        self.servos.stop_all()

        self.assertFalse(
            self.servos.is_running(1)
        )

        self.assertFalse(
            self.servos.is_running(2)
        )

    # TEST 7: Invalid servo ID
    def test_invalid_servo(self):

        with self.assertRaises(ValueError):
            self.servos.dispense(3, now=0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
