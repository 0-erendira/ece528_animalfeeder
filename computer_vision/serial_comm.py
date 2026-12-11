
import serial

from config import (
    SERIAL_PORT,
    SERIAL_BAUD_RATE,
    SERIAL_TIMEOUT,
    SERIAL_WRITE_TIMEOUT
)

from protocol import FeederProtocol


class SerialCommunication:

    def __init__(
        self,
        port=SERIAL_PORT,
        baudrate=SERIAL_BAUD_RATE,
        timeout=SERIAL_TIMEOUT
    ):

        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout

        self.connection = None

        self.receive_buffer = bytearray()

    def connect(self):

        if self.is_connected():
            return

        self.connection = serial.serial_for_url(
            self.port,
            baudrate=self.baudrate,
            bytesize=serial.EIGHTBITS,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            timeout=self.timeout,
            write_timeout=SERIAL_WRITE_TIMEOUT
        )

        self.receive_buffer.clear()

        print(f"[SERIAL] Connected to {self.port}")

    def is_connected(self):

        return (
            self.connection is not None
            and self.connection.is_open
        )

    def send(self, data):

        if not self.is_connected():
            raise RuntimeError("Serial connection is closed")

        if not isinstance(data, bytes):
            raise TypeError("Serial data must be bytes")

        bytes_sent = self.connection.write(data)

        if bytes_sent != len(data):
            raise IOError("Incomplete serial transmission")

        return bytes_sent

    def send_feed(self, servo_id):

        data = FeederProtocol.encode_feed(servo_id)

        return self.send(data)

    def send_stop(self, servo_id):

        data = FeederProtocol.encode_stop(servo_id)

        return self.send(data)

    def send_stop_all(self):

        data = FeederProtocol.encode_stop_all()

        return self.send(data)

    def send_ping(self):

        data = FeederProtocol.encode_ping()

        return self.send(data)

    def receive_raw(self):

        if not self.is_connected():
            raise RuntimeError("Serial connection is closed")

        # Read available bytes without waiting for a full line
        available = self.connection.in_waiting

        if available > 0:

            self.receive_buffer.extend(
                self.connection.read(available)
            )

        # Check for a complete message
        newline_index = self.receive_buffer.find(b"\n")

        if newline_index == -1:
            return None

        # Extract one complete message
        message = bytes(
            self.receive_buffer[:newline_index + 1]
        )

        # Preserve any remaining bytes
        del self.receive_buffer[:newline_index + 1]

        return message

    def receive_response(self):

        data = self.receive_raw()

        if data is None:
            return None

        return FeederProtocol.decode_response(data)

    def disconnect(self):

        if self.connection is not None:

            self.connection.close()
            self.connection = None

        self.receive_buffer.clear()

        print("[SERIAL] Connection closed")
