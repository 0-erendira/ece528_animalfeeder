
import sys
import unittest

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(
    0,
    str(ROOT / "computer_vision")
)

from mock_msp432 import MockMSP432
from protocol import FeederProtocol
from config import DISPENSE_DURATION


class TestMockMSP432(unittest.TestCase):

    def setUp(self):

        self.msp = MockMSP432()

    # TEST 1: Connection check
    def test_ping(self):

        self.msp.receive(
            FeederProtocol.encode_ping(),
            now=0
        )

        self.assertEqual(
            self.msp.read_response(),
            b"PONG\n"
        )

    # TEST 2: Turtle feeding request
    def test_feed_turtle(self):

        self.msp.receive(
            FeederProtocol.encode_feed(1),
            now=0
        )

        self.assertEqual(
            self.msp.read_response(),
            b"ACK,1\n"
        )

        self.assertTrue(
            self.msp.servos.is_running(1)
        )

    # TEST 3: Squirrel feeding request
    def test_feed_squirrel(self):

        self.msp.receive(
            FeederProtocol.encode_feed(2),
            now=0
        )

        self.assertEqual(
            self.msp.read_response(),
            b"ACK,2\n"
        )

        self.assertTrue(
            self.msp.servos.is_running(2)
        )

    # TEST 4: Automatic completion
    def test_done(self):

        self.msp.receive(b"FEED,1\n", now=0)

        self.msp.read_response()

        self.msp.update(
            now=DISPENSE_DURATION / 2
        )

        self.assertIsNone(
            self.msp.read_response()
        )

        self.msp.update(
            now=DISPENSE_DURATION
        )

        self.assertEqual(
            self.msp.read_response(),
            b"DONE,1\n"
        )

        self.assertFalse(
            self.msp.servos.is_running(1)
        )

    # TEST 5: Reject active motor
    def test_busy(self):

        self.msp.receive(b"FEED,1\n", now=0)
        self.msp.read_response()

        self.msp.receive(b"FEED,1\n", now=0)

        self.assertEqual(
            self.msp.read_response(),
            b"ERR,BUSY\n"
        )

    # TEST 6: Invalid command
    def test_invalid_command(self):

        self.msp.receive(b"HELLO\n", now=0)

        self.assertEqual(
            self.msp.read_response(),
            b"ERR,INVALID\n"
        )

    # TEST 7: Invalid servo
    def test_invalid_servo(self):

        self.msp.receive(b"FEED,3\n", now=0)

        self.assertEqual(
            self.msp.read_response(),
            b"ERR,INVALID\n"
        )

    # TEST 8: Stop selected motor
    def test_stop(self):

        self.msp.receive(b"FEED,1\n", now=0)
        self.msp.read_response()

        self.msp.receive(b"STOP,1\n", now=0)

        self.assertEqual(
            self.msp.read_response(),
            b"DONE,1\n"
        )

        self.assertFalse(
            self.msp.servos.is_running(1)
        )

    # TEST 9: Stop all motors
    def test_stop_all(self):

        self.msp.receive(
            b"FEED,1\nFEED,2\n",
            now=0
        )

        self.msp.read_response()
        self.msp.read_response()

        self.msp.receive(
            b"STOP,ALL\n",
            now=0
        )

        self.assertEqual(
            self.msp.read_response(),
            b"DONE,1\n"
        )

        self.assertEqual(
            self.msp.read_response(),
            b"DONE,2\n"
        )

        self.assertFalse(
            self.msp.servos.is_running(1)
        )

        self.assertFalse(
            self.msp.servos.is_running(2)
        )

    # TEST 10: Partial command
    def test_partial_command(self):

        self.msp.receive(b"FEED,", now=0)

        self.assertIsNone(
            self.msp.read_response()
        )

        self.msp.receive(b"1\n", now=0)

        self.assertEqual(
            self.msp.read_response(),
            b"ACK,1\n"
        )

    # TEST 11: Multiple commands
    def test_multiple_commands(self):

        self.msp.receive(
            b"PING\nFEED,2\n",
            now=0
        )

        self.assertEqual(
            self.msp.read_response(),
            b"PONG\n"
        )

        self.assertEqual(
            self.msp.read_response(),
            b"ACK,2\n"
        )

    # TEST 12: No duplicate completion
    def test_no_duplicate_done(self):

        self.msp.receive(b"FEED,1\n", now=0)
        self.msp.read_response()

        self.msp.update(now=DISPENSE_DURATION)

        self.assertEqual(
            self.msp.read_response(),
            b"DONE,1\n"
        )

        self.msp.update(
            now=DISPENSE_DURATION + 1
        )

        self.assertIsNone(
            self.msp.read_response()
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
