import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(
    0,
    str(ROOT / "computer_vision")
)

from feeding_logic import FeedingController

from config import (
    REQUIRED_FRAMES,
    ABSENCE_FRAMES,
    FEEDING_COOLDOWNS,
    CONFIDENCE_THRESHOLDS,
    SERVO_MAPPING
)


class TestFeedingController(unittest.TestCase):

    def setUp(self):

        self.controller = FeedingController()

        self.turtle = {
            "animal": "turtle",
            "confidence": 1.0
        }

        self.squirrel = {
            "animal": "squirrel",
            "confidence": 1.0
        }

    # TEST 1: Turtle detection
    def test_turtle_detection(self):

        for frame in range(1, REQUIRED_FRAMES):

            self.assertEqual(
                self.controller.update(
                    [self.turtle], now=frame
                ),
                []
            )

        commands = self.controller.update(
            [self.turtle],
            now=REQUIRED_FRAMES
        )

        self.assertEqual(len(commands), 1)
        self.assertEqual(commands[0]["animal"], "turtle")
        self.assertEqual(
            commands[0]["servo"],
            SERVO_MAPPING["turtle"]
        )

    # TEST 2: Squirrel detection
    def test_squirrel_detection(self):

        for frame in range(1, REQUIRED_FRAMES):

            self.assertEqual(
                self.controller.update(
                    [self.squirrel], now=frame
                ),
                []
            )

        commands = self.controller.update(
            [self.squirrel],
            now=REQUIRED_FRAMES
        )

        self.assertEqual(len(commands), 1)
        self.assertEqual(commands[0]["animal"], "squirrel")
        self.assertEqual(
            commands[0]["servo"],
            SERVO_MAPPING["squirrel"]
        )

    # TEST 3: Reject low confidence
    def test_low_confidence(self):

        detection = {
            "animal": "turtle",
            "confidence": CONFIDENCE_THRESHOLDS["turtle"] / 2
        }

        for frame in range(REQUIRED_FRAMES + 5):

            self.assertEqual(
                self.controller.update(
                    [detection], now=frame
                ),
                []
            )

    # TEST 4: Empty frames
    def test_empty_frames(self):

        for frame in range(REQUIRED_FRAMES + 5):

            self.assertEqual(
                self.controller.update([], now=frame),
                []
            )

    # TEST 5: Interrupted detection
    def test_interrupted_detection(self):

        now = 0

        for _ in range(REQUIRED_FRAMES - 1):

            self.assertEqual(
                self.controller.update(
                    [self.turtle], now=now
                ),
                []
            )

            now += 1

        self.controller.update([], now=now)
        now += 1

        for _ in range(REQUIRED_FRAMES - 1):

            self.assertEqual(
                self.controller.update(
                    [self.turtle], now=now
                ),
                []
            )

            now += 1

        commands = self.controller.update(
            [self.turtle], now=now
        )

        self.assertEqual(len(commands), 1)

    # TEST 6: Continuous presence
    def test_no_repeated_feeding(self):

        all_commands = []

        duration = (
            REQUIRED_FRAMES
            + int(FEEDING_COOLDOWNS["turtle"])
            + 10
        )

        for frame in range(duration):

            all_commands.extend(
                self.controller.update(
                    [self.turtle], now=frame
                )
            )

        self.assertEqual(len(all_commands), 1)

    # TEST 7: Cooldown enforcement
    def test_cooldown(self):

        cooldown = FEEDING_COOLDOWNS["turtle"]

        self.assertGreater(cooldown, 0)

        for frame in range(REQUIRED_FRAMES):

            commands = self.controller.update(
                [self.turtle], now=frame
            )

        self.assertEqual(len(commands), 1)

        first_feed = REQUIRED_FRAMES - 1

        step = cooldown / (
            ABSENCE_FRAMES + REQUIRED_FRAMES + 2
        )

        now = first_feed

        # Confirm absence
        for _ in range(ABSENCE_FRAMES):

            now += step
            self.controller.update([], now=now)

        # Animal returns during cooldown
        for _ in range(REQUIRED_FRAMES):

            now += step

            self.assertEqual(
                self.controller.update(
                    [self.turtle], now=now
                ),
                []
            )

        # Cooldown expires
        commands = self.controller.update(
            [self.turtle],
            now=first_feed + cooldown + 0.001
        )

        self.assertEqual(len(commands), 1)

    # TEST 8: Animal leaves and returns
    def test_animal_rearming(self):

        for frame in range(REQUIRED_FRAMES):

            self.controller.update(
                [self.turtle], now=frame
            )

        now = REQUIRED_FRAMES

        for _ in range(ABSENCE_FRAMES):

            self.controller.update([], now=now)
            now += 1

        now += FEEDING_COOLDOWNS["turtle"]

        for _ in range(REQUIRED_FRAMES - 1):

            self.assertEqual(
                self.controller.update(
                    [self.turtle], now=now
                ),
                []
            )

            now += 1

        commands = self.controller.update(
            [self.turtle], now=now
        )

        self.assertEqual(len(commands), 1)

    # TEST 9: Both animals
    def test_both_animals(self):

        for frame in range(REQUIRED_FRAMES - 1):

            self.assertEqual(
                self.controller.update(
                    [self.turtle, self.squirrel],
                    now=frame
                ),
                []
            )

        commands = self.controller.update(
            [self.turtle, self.squirrel],
            now=REQUIRED_FRAMES - 1
        )

        self.assertEqual(len(commands), 2)

        servos = {
            command["servo"]
            for command in commands
        }

        self.assertEqual(
            servos,
            set(SERVO_MAPPING.values())
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
