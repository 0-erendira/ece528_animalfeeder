
import time

from virtual_servo import VirtualServoController


class MockMSP432:

    def __init__(self):

        self.servos = VirtualServoController()

        self.receive_buffer = bytearray()
        self.responses = []

    def receive(self, data, now=None):

        if now is None:
            now = time.monotonic()

        # Store incoming bytes
        self.receive_buffer.extend(data)

        # Process complete messages
        while b"\n" in self.receive_buffer:

            index = self.receive_buffer.index(b"\n")

            message = bytes(
                self.receive_buffer[:index + 1]
            )

            del self.receive_buffer[:index + 1]

            try:

                command = message.decode(
                    "ascii"
                ).rstrip("\r\n")

                self.process_command(command, now)

            except UnicodeDecodeError:

                self.responses.append(
                    b"ERR,INVALID\n"
                )

    def process_command(self, command, now):

        parts = command.split(",")

        # Connection check
        if command == "PING":

            self.responses.append(b"PONG\n")
            return

        # Stop all servos
        if command == "STOP,ALL":

            self.servos.stop_all()

            for servo_id in (1, 2):

                self.responses.append(
                    f"DONE,{servo_id}\n".encode("ascii")
                )

            return

        # Validate command format
        if len(parts) != 2:

            self.responses.append(
                b"ERR,INVALID\n"
            )

            return

        action, servo = parts

        if servo not in ("1", "2"):

            self.responses.append(
                b"ERR,INVALID\n"
            )

            return

        servo_id = int(servo)

        # Feeding request
        if action == "FEED":

            started = self.servos.dispense(
                servo_id,
                now
            )

            if started:

                self.responses.append(
                    f"ACK,{servo_id}\n".encode("ascii")
                )

            else:

                self.responses.append(
                    b"ERR,BUSY\n"
                )

        # Stop selected motor
        elif action == "STOP":

            self.servos.stop(servo_id)

            self.responses.append(
                f"DONE,{servo_id}\n".encode("ascii")
            )

        else:

            self.responses.append(
                b"ERR,INVALID\n"
            )

    def update(self, now=None):

        if now is None:
            now = time.monotonic()

        previous_states = self.servos.running.copy()

        # Update simulated motor timers
        self.servos.update(now)

        # Detect completed motor cycles
        for servo_id in previous_states:

            if (
                previous_states[servo_id]
                and not self.servos.is_running(servo_id)
            ):

                self.responses.append(
                    f"DONE,{servo_id}\n".encode("ascii")
                )

    def read_response(self):

        if not self.responses:
            return None

        return self.responses.pop(0)
