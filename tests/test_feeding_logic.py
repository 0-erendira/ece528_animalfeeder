
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(
    0,
    str(ROOT / "computer_vision")
)

from feeding_logic import FeedingController


class TestFeedingController(unittest.TestCase):

    def setUp(self):

        self.controller = FeedingController()

        self.turtle = {
            "animal": "turtle",
            "confidence": 0.95
        }

        self.squirrel = {
            "animal": "squirrel",
            "confidence": 0.92
        }

    # TEST 1: Turtle activates Servo 1
    def test_turtle_detection(self):

        for frame in range(1, 5):
            commands = self.controller.update(
                [self.turtle], now=frame
            )
            self.assertEqual(commands, [])

        commands = self.controller.update(
            [self.turtle], now=5
        )

        self.assertEqual(len(commands), 1)
        self.assertEqual(commands[0]["animal"], "turtle")
        self.assertEqual(commands[0]["servo"], 1)

    # TEST 2: Squirrel activates Servo 2
    def test_squirrel_detection(self):

        for frame in range(1, 5):
            commands = self.controller.update(
                [self.squirrel], now=frame
            )
            self.assertEqual(commands, [])

        commands = self.controller.update(
            [self.squirrel], now=5
        )

        self.assertEqual(len(commands), 1)
        self.assertEqual(commands[0]["animal"], "squirrel")
        self.assertEqual(commands[0]["servo"], 2)

    # TEST 3: Reject low-confidence detections
    def test_low_confidence(self):

        detection = {
            "animal": "turtle",
            "confidence": 0.40
        }

        for frame in range(1, 11):

            commands = self.controller.update(
                [detection], now=frame
            )

            self.assertEqual(commands, [])

    # TEST 4: No animals present
    def test_empty_frames(self):

        for frame in range(1, 11):

            commands = self.controller.update(
                [], now=frame
            )

            self.assertEqual(commands, [])

    # TEST 5: Interrupted animal detection
    def test_interrupted_detection(self):

        for frame in range(1, 4):

            self.assertEqual(
                self.controller.update(
                    [self.turtle], now=frame
                ),
                []
            )

        # Animal disappears
        self.controller.update([], now=4)

        # Confirmation must start again
        for frame in range(5, 9):

            commands = self.controller.update(
                [self.turtle], now=frame
            )

            self.assertEqual(commands, [])

        commands = self.controller.update(
            [self.turtle], now=9
        )

        self.assertEqual(len(commands), 1)

    # TEST 6: Continuous presence
    def test_no_repeated_feeding(self):

        all_commands = []

        for frame in range(1, 101):

            commands = self.controller.update(
                [self.turtle], now=frame
            )

            all_commands.extend(commands)

        self.assertEqual(len(all_commands), 1)

    # TEST 7: Cooldown enforcement
    def test_cooldown(self):

        # First feeding occurs at time 5
        for frame in range(1, 6):

            self.controller.update(
                [self.turtle], now=frame
            )

        # Animal leaves for five frames
        for frame in range(6, 11):

            self.controller.update([], now=frame)

        # Animal returns before cooldown expires
        for frame in range(11, 35):

            commands = self.controller.update(
                [self.turtle], now=frame
            )

            self.assertEqual(commands, [])

        # Cooldown expires at time 35
        commands = self.controller.update(
            [self.turtle], now=35
        )

        self.assertEqual(len(commands), 1)

    # TEST 8: Animal leaves and returns
    def test_animal_rearming(self):

        for frame in range(1, 6):

            self.controller.update(
                [self.turtle], now=frame
            )

        # Animal remains absent
        for frame in range(6, 40):

            self.controller.update([], now=frame)

        # Animal returns after cooldown
        for frame in range(40, 44):

            commands = self.controller.update(
                [self.turtle], now=frame
            )

            self.assertEqual(commands, [])

        commands = self.controller.update(
            [self.turtle], now=44
        )

        self.assertEqual(len(commands), 1)

    # TEST 9: Both animals detected
    def test_both_animals(self):

        for frame in range(1, 5):

            commands = self.controller.update(
                [self.turtle, self.squirrel],
                now=frame
            )

            self.assertEqual(commands, [])

        commands = self.controller.update(
            [self.turtle, self.squirrel],
            now=5
        )

        self.assertEqual(len(commands), 2)

        servos = {
            command["servo"]
            for command in commands
        }

        self.assertEqual(servos, {1, 2})


if __name__ == "__main__":
    unittest.main(verbosity=2)
