
from serial_comm import SerialCommunication
from mock_msp432 import MockMSP432


class MockSerialBridge:

    def __init__(self):

        self.comm = SerialCommunication(
            port="loop://"
        )

        self.msp = MockMSP432()

        self.comm.connect()

    def send(self, data, now=None):

        # Transmit command through loopback
        bytes_sent = self.comm.send(data)

        # Deliver transmitted command to mock MSP432
        while True:

            message = self.comm.receive_raw()

            if message is None:
                break

            self.msp.receive(message, now)

        return bytes_sent

    def update(self, now=None):

        # Update simulated microcontroller timers
        self.msp.update(now)

    def receive_response(self):

        # Retrieve response from mock MSP432
        response = self.msp.read_response()

        if response is None:
            return None

        # Transmit response through loopback
        self.comm.send(response)

        # Decode response
        return self.comm.receive_response()

    def disconnect(self):

        self.msp.servos.stop_all()
        self.comm.disconnect()
