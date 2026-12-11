
import time

from config import (
    DISPENSE_DURATION,
    SERVO_STOP_PULSE,
    SERVO_RUN_PULSE
)


class VirtualServoController:

    def __init__(self):

        self.running = {
            1: False,
            2: False
        }

        self.pulse_widths = {
            1: SERVO_STOP_PULSE,
            2: SERVO_STOP_PULSE
        }

        self.stop_times = {
            1: None,
            2: None
        }

        self.dispense_counts = {
            1: 0,
            2: 0
        }

    def dispense(self, servo_id, now=None):

        if now is None:
            now = time.monotonic()

        if servo_id not in self.running:
            raise ValueError("Invalid servo ID")

        # Prevent restarting an active servo
        if self.running[servo_id]:
            return False

        # Start rotating
        self.running[servo_id] = True

        self.pulse_widths[servo_id] = (
            SERVO_RUN_PULSE
        )

        # Schedule the stopping time
        self.stop_times[servo_id] = (
            now + DISPENSE_DURATION
        )

        self.dispense_counts[servo_id] += 1

        print(f"[SERVO {servo_id}] START")
        print(f"PWM: {SERVO_RUN_PULSE} us")
        print(f"Duration: {DISPENSE_DURATION}s")

        return True

    def stop(self, servo_id):

        if servo_id not in self.running:
            raise ValueError("Invalid servo ID")

        self.running[servo_id] = False

        self.pulse_widths[servo_id] = (
            SERVO_STOP_PULSE
        )

        self.stop_times[servo_id] = None

        print(f"[SERVO {servo_id}] STOP")
        print(f"PWM: {SERVO_STOP_PULSE} us")

    def update(self, now=None):

        if now is None:
            now = time.monotonic()

        for servo_id in self.running:

            stop_time = self.stop_times[servo_id]

            if stop_time is None:
                continue

            if now >= stop_time:
                self.stop(servo_id)

    def is_running(self, servo_id):

        return self.running[servo_id]

    def stop_all(self):

        for servo_id in self.running:
            self.stop(servo_id)

        print("[SYSTEM] All servos stopped.")
