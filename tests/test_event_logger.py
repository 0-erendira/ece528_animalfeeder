
import sys
import csv
import unittest
import tempfile

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(
    0,
    str(ROOT / "computer_vision")
)

from event_logger import EventLogger


class TestEventLogger(unittest.TestCase):

    def setUp(self):

        self.temp_dir = tempfile.TemporaryDirectory()

        self.log_file = (
            Path(self.temp_dir.name)
            / "logs"
            / "test_events.csv"
        )

        self.logger = EventLogger(
            log_file=self.log_file,
            enabled=True,
            mode="simulation"
        )

    def tearDown(self):

        self.temp_dir.cleanup()

    def read_events(self):

        with self.log_file.open(
            "r",
            newline="",
            encoding="utf-8"
        ) as file:

            return list(csv.DictReader(file))

    # TEST 1: File creation
    def test_file_creation(self):

        self.assertTrue(
            self.log_file.exists()
        )

    # TEST 2: Correct CSV header
    def test_header(self):

        with self.log_file.open(
            "r",
            encoding="utf-8"
        ) as file:

            reader = csv.reader(file)

            header = next(reader)

        self.assertEqual(
            header,
            EventLogger.FIELDNAMES
        )

    # TEST 3: Record a feeding event
    def test_log_event(self):

        self.logger.log(
            event="FEED_REQUEST",
            animal="turtle",
            confidence=0.94,
            servo_id=1
        )

        events = self.read_events()

        self.assertEqual(len(events), 1)

        self.assertEqual(
            events[0]["animal"],
            "turtle"
        )

        self.assertEqual(
            events[0]["event"],
            "FEED_REQUEST"
        )

        self.assertEqual(
            events[0]["servo_id"],
            "1"
        )

        self.assertAlmostEqual(
            float(events[0]["confidence"]),
            0.94
        )

        self.assertEqual(
            events[0]["mode"],
            "simulation"
        )

    # TEST 4: Append multiple events
    def test_multiple_events(self):

        self.logger.log("STARTUP")

        self.logger.log(
            "FEED_REQUEST",
            animal="squirrel",
            servo_id=2
        )

        self.logger.log("SHUTDOWN")

        events = self.read_events()

        self.assertEqual(len(events), 3)

        self.assertEqual(
            events[0]["event"],
            "STARTUP"
        )

        self.assertEqual(
            events[2]["event"],
            "SHUTDOWN"
        )

    # TEST 5: Preserve previous records
    def test_persistence(self):

        self.logger.log("STARTUP")

        new_logger = EventLogger(
            log_file=self.log_file,
            enabled=True
        )

        new_logger.log("SHUTDOWN")

        events = self.read_events()

        self.assertEqual(len(events), 2)

    # TEST 6: Disable logging
    def test_disabled_logging(self):

        disabled_file = (
            Path(self.temp_dir.name)
            / "disabled.csv"
        )

        logger = EventLogger(
            log_file=disabled_file,
            enabled=False
        )

        logger.log("STARTUP")

        self.assertFalse(
            disabled_file.exists()
        )

    # TEST 7: Timestamp generation
    def test_timestamp(self):

        self.logger.log("STARTUP")

        events = self.read_events()

        self.assertTrue(
            events[0]["timestamp"]
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
