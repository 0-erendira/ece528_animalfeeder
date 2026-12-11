
import sys
import unittest

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(
    0,
    str(ROOT / "computer_vision")
)

from mock_serial_bridge import MockSerialBridge

from communication_controller import (
    CommunicationController
)

from config import (
    ACK_TIMEOUT,
    COMPLETION_TIMEOUT,
    DISPENSE_DURATION
)


class SilentTransport:

    # Simulates a device that never responds

    def send(self, data, now=None):
        return len(data)

    def update(self, now=None):
        pass

    def receive_response(self):
        return None


class TestCommunicationController(unittest.TestCase):

    def setUp(self):

        self.bridge = MockSerialBridge()

        self.controller = CommunicationController(
            self.bridge
        )

    def tearDown(self):

        self.bridge.disconnect()

    # TEST 1: Initial state
    def test_initial_state(self):

        self.assertEqual(
            self.controller.get_state(1),
            "IDLE"
        )

        self.assertEqual(
            self.controller.get_state(2),
            "IDLE"
        )

    # TEST 2: Send feeding request
    def test_feed_request(self):

        self.assertTrue(
            self.controller.request_feed(1, now=0)
        )

        self.assertEqual(
            self.controller.get_state(1),
            "WAITING_ACK"
        )

    # TEST 3: Receive acknowledgment
    def test_acknowledgment(self):

        self.controller.request_feed(1, now=0)

        self.controller.update(now=0)

        self.assertEqual(
            self.controller.get_state(1),
            "RUNNING"
        )

    # TEST 4: Successful completion
    def test_completion(self):

        self.controller.request_feed(1, now=0)

        self.controller.update(now=0)

        self.controller.update(
            now=DISPENSE_DURATION
        )

        self.assertEqual(
            self.controller.get_state(1),
            "IDLE"
        )

        self.assertEqual(
            self.controller.completed_counts[1],
            1
        )

    # TEST 5: Prevent duplicate requests
    def test_duplicate_request(self):

        self.controller.request_feed(1, now=0)

        self.assertFalse(
            self.controller.request_feed(1, now=0)
        )

    # TEST 6: Independent motors
    def test_independent_motors(self):

        self.controller.request_feed(1, now=0)

        self.controller.request_feed(2, now=0)

        self.controller.update(now=0)

        self.assertEqual(
            self.controller.get_state(1),
            "RUNNING"
        )

        self.assertEqual(
            self.controller.get_state(2),
            "RUNNING"
        )

    # TEST 7: Missing acknowledgment
    def test_ack_timeout(self):

        controller = CommunicationController(
            SilentTransport()
        )

        controller.request_feed(1, now=0)

        controller.update(
            now=ACK_TIMEOUT + 0.1
        )

        self.assertEqual(
            controller.get_state(1),
            "ERROR"
        )

    # TEST 8: Missing completion
    def test_completion_timeout(self):

        controller = CommunicationController(
            SilentTransport()
        )

        controller.request_feed(1, now=0)

        controller.handle_response(
            {"type": "ACK", "servo": 1},
            now=0
        )

        controller.update(
            now=COMPLETION_TIMEOUT + 0.1
        )

        self.assertEqual(
            controller.get_state(1),
            "ERROR"
        )

    # TEST 9: Reject requests after timeout
    def test_error_lock(self):

        controller = CommunicationController(
            SilentTransport()
        )

        controller.request_feed(1, now=0)

        controller.update(
            now=ACK_TIMEOUT + 0.1
        )

        self.assertFalse(
            controller.request_feed(
                1,
                now=ACK_TIMEOUT + 1
            )
        )

    # TEST 10: Invalid motor
    def test_invalid_servo(self):

        with self.assertRaises(ValueError):

            self.controller.request_feed(
                3,
                now=0
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
