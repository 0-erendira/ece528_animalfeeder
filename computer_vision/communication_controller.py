
import time

from config import (
    ACK_TIMEOUT,
    COMPLETION_TIMEOUT
)

from protocol import FeederProtocol


class CommunicationController:

    def __init__(self, transport):

        self.transport = transport

        self.states = {
            1: "IDLE",
            2: "IDLE"
        }

        self.deadlines = {
            1: None,
            2: None
        }

        self.completed_counts = {
            1: 0,
            2: 0
        }

    def request_feed(self, servo_id, now=None):

        if now is None:
            now = time.monotonic()

        if servo_id not in self.states:
            raise ValueError("Invalid servo ID")

        # Reject requests for unavailable motors
        if self.states[servo_id] != "IDLE":
            return False

        data = FeederProtocol.encode_feed(
            servo_id
        )

        # Record pending request before transmission
        self.states[servo_id] = "WAITING_ACK"

        self.deadlines[servo_id] = (
            now + ACK_TIMEOUT
        )

        try:

            self.transport.send(data, now)

        except Exception:

            self.states[servo_id] = "ERROR"
            self.deadlines[servo_id] = None

            raise

        print(f"[TX] FEED,{servo_id}")

        return True

    def handle_response(self, response, now):

        response_type = response["type"]

        if response_type == "PONG":

            print("[RX] PONG")
            return

        if response_type == "ERR":

            print(f"[RX] ERROR: {response['reason']}")

            # Error responses do not identify a servo.
            # Mark outstanding requests as uncertain.
            for servo_id in self.states:

                if self.states[servo_id] in (
                    "WAITING_ACK",
                    "RUNNING"
                ):

                    self.states[servo_id] = "ERROR"
                    self.deadlines[servo_id] = None

            return

        servo_id = response["servo"]

        if response_type == "ACK":

            if self.states[servo_id] != "WAITING_ACK":
                return

            self.states[servo_id] = "RUNNING"

            self.deadlines[servo_id] = (
                now + COMPLETION_TIMEOUT
            )

            print(f"[RX] ACK,{servo_id}")

        elif response_type == "DONE":

            if self.states[servo_id] != "RUNNING":
                return

            self.states[servo_id] = "IDLE"
            self.deadlines[servo_id] = None

            self.completed_counts[servo_id] += 1

            print(f"[RX] DONE,{servo_id}")

    def update(self, now=None):

        if now is None:
            now = time.monotonic()

        # Update simulated microcontroller
        self.transport.update(now)

        # Check request deadlines
        for servo_id in self.states:

            deadline = self.deadlines[servo_id]

            if deadline is None:
                continue

            if now >= deadline:

                print(
                    f"[TIMEOUT] Servo {servo_id}: "
                    f"{self.states[servo_id]}"
                )

                self.states[servo_id] = "ERROR"
                self.deadlines[servo_id] = None

        # Process available responses
        while True:

            response = (
                self.transport.receive_response()
            )

            if response is None:
                break

            self.handle_response(response, now)

    def get_state(self, servo_id):

        return self.states[servo_id]
