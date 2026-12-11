import sys
import unittest

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(
    0,
    str(ROOT / "computer_vision")
)

from serial_comm import SerialCommunication


class TestSerialCommunication(unittest.TestCase):

    def setUp(self):

        self.comm = SerialCommunication(
            port="loop://"
        )

        self.comm.connect()

    def tearDown(self):

        self.comm.disconnect()

    # TEST 1: Connection
    def test_connection(self):

        self.assertTrue(
            self.comm.is_connected()
        )

    # TEST 2: Disconnect
    def test_disconnect(self):

        self.comm.disconnect()

        self.assertFalse(
            self.comm.is_connected()
        )

    # TEST 3: Send ping
    def test_send_ping(self):

        self.comm.send_ping()

        self.assertEqual(
            self.comm.receive_raw(),
            b"PING\n"
        )

    # TEST 4: Send turtle feeding command
    def test_send_feed_turtle(self):

        self.comm.send_feed(1)

        self.assertEqual(
            self.comm.receive_raw(),
            b"FEED,1\n"
        )

    # TEST 5: Send squirrel feeding command
    def test_send_feed_squirrel(self):

        self.comm.send_feed(2)

        self.assertEqual(
            self.comm.receive_raw(),
            b"FEED,2\n"
        )

    # TEST 6: Stop selected servo
    def test_send_stop(self):

        self.comm.send_stop(1)

        self.assertEqual(
            self.comm.receive_raw(),
            b"STOP,1\n"
        )

    # TEST 7: Stop all servos
    def test_send_stop_all(self):

        self.comm.send_stop_all()

        self.assertEqual(
            self.comm.receive_raw(),
            b"STOP,ALL\n"
        )

    # TEST 8: No incoming data
    def test_no_data(self):

        self.assertIsNone(
            self.comm.receive_raw()
        )

    # TEST 9: Partial message
    def test_partial_message(self):

        self.comm.send(b"ACK,")

        self.assertIsNone(
            self.comm.receive_raw()
        )

        self.comm.send(b"1\n")

        self.assertEqual(
            self.comm.receive_raw(),
            b"ACK,1\n"
        )

    # TEST 10: Multiple messages
    def test_multiple_messages(self):

        self.comm.send(
            b"ACK,1\nDONE,1\n"
        )

        self.assertEqual(
            self.comm.receive_raw(),
            b"ACK,1\n"
        )

        self.assertEqual(
            self.comm.receive_raw(),
            b"DONE,1\n"
        )

    # TEST 11: Decode a simulated response
    def test_receive_response(self):

        self.comm.send(b"ACK,2\n")

        self.assertEqual(
            self.comm.receive_response(),
            {
                "type": "ACK",
                "servo": 2
            }
        )

    # TEST 12: Reject invalid servo
    def test_invalid_servo(self):

        with self.assertRaises(ValueError):

            self.comm.send_feed(3)

    # TEST 13: Send while disconnected
    def test_send_disconnected(self):

        self.comm.disconnect()

        with self.assertRaises(RuntimeError):

            self.comm.send_ping()

    # TEST 14: Receive while disconnected
    def test_receive_disconnected(self):

        self.comm.disconnect()

        with self.assertRaises(RuntimeError):

            self.comm.receive_raw()


if __name__ == "__main__":
    unittest.main(verbosity=2)
