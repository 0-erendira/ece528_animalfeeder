
import sys
import unittest

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(
    0,
    str(ROOT / "computer_vision")
)

from protocol import FeederProtocol


class TestFeederProtocol(unittest.TestCase):

    # TEST 1: Turtle feeding command
    def test_feed_turtle(self):

        self.assertEqual(
            FeederProtocol.encode_feed(1),
            b"FEED,1\n"
        )

    # TEST 2: Squirrel feeding command
    def test_feed_squirrel(self):

        self.assertEqual(
            FeederProtocol.encode_feed(2),
            b"FEED,2\n"
        )

    # TEST 3: Invalid servo
    def test_invalid_servo(self):

        with self.assertRaises(ValueError):

            FeederProtocol.encode_feed(3)

    # TEST 4: Stop selected servo
    def test_stop(self):

        self.assertEqual(
            FeederProtocol.encode_stop(1),
            b"STOP,1\n"
        )

    # TEST 5: Stop all servos
    def test_stop_all(self):

        self.assertEqual(
            FeederProtocol.encode_stop_all(),
            b"STOP,ALL\n"
        )

    # TEST 6: Ping command
    def test_ping(self):

        self.assertEqual(
            FeederProtocol.encode_ping(),
            b"PING\n"
        )

    # TEST 7: FeedingController integration
    def test_encode_command(self):

        command = {
            "action": "FEED",
            "animal": "turtle",
            "servo": 1
        }

        self.assertEqual(
            FeederProtocol.encode_command(command),
            b"FEED,1\n"
        )

    # TEST 8: Decode acknowledgment
    def test_ack(self):

        response = FeederProtocol.decode_response(
            b"ACK,1\n"
        )

        self.assertEqual(
            response,
            {
                "type": "ACK",
                "servo": 1
            }
        )

    # TEST 9: Decode completion
    def test_done(self):

        response = FeederProtocol.decode_response(
            b"DONE,2\n"
        )

        self.assertEqual(
            response,
            {
                "type": "DONE",
                "servo": 2
            }
        )

    # TEST 10: Decode connection response
    def test_pong(self):

        self.assertEqual(
            FeederProtocol.decode_response(b"PONG\n"),
            {"type": "PONG"}
        )

    # TEST 11: Decode error
    def test_error(self):

        self.assertEqual(
            FeederProtocol.decode_response(
                b"ERR,BUSY\n"
            ),
            {
                "type": "ERR",
                "reason": "BUSY"
            }
        )

    # TEST 12: Reject malformed responses
    def test_invalid_response(self):

        invalid_responses = [
            b"HELLO\n",
            b"ACK,3\n",
            b"ACK\n",
            b"DONE,abc\n",
            b"ERR\n",
            b"ACK,1",
            b"PONG,1\n"
        ]

        for response in invalid_responses:

            with self.subTest(response=response):

                with self.assertRaises(ValueError):

                    FeederProtocol.decode_response(
                        response
                    )


if __name__ == "__main__":
    unittest.main(verbosity=2)
