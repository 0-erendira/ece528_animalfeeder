import time

from config import (
    REQUIRED_FRAMES,
    ABSENCE_FRAMES,
    FEEDING_COOLDOWNS,
    CONFIDENCE_THRESHOLDS,
    SERVO_MAPPING
)


class FeedingController:

    def __init__(self):

        self.animals = ["turtle", "squirrel"]

        self.consecutive_frames = {
            animal: 0 for animal in self.animals
        }

        self.absence_frames = {
            animal: 0 for animal in self.animals
        }

        self.last_feeding = {
            animal: None for animal in self.animals
        }

        self.presence_locked = {
            animal: False for animal in self.animals
        }

    def cooldown_remaining(self, animal, now=None):

        if now is None:
            now = time.monotonic()

        last = self.last_feeding[animal]

        if last is None:
            return 0

        elapsed = now - last

        return max(
            0,
            FEEDING_COOLDOWNS[animal] - elapsed
        )

    def update(self, detections, now=None):

        if now is None:
            now = time.monotonic()

        detected_animals = set()
        commands = []

        # Determine which animals are present
        for detection in detections:

            animal = detection["animal"]
            confidence = detection["confidence"]

            if animal not in self.animals:
                continue

            if confidence >= CONFIDENCE_THRESHOLDS[animal]:
                detected_animals.add(animal)

        # Process each animal independently
        for animal in self.animals:

            if animal in detected_animals:

                self.consecutive_frames[animal] += 1
                self.absence_frames[animal] = 0

            else:

                self.consecutive_frames[animal] = 0
                self.absence_frames[animal] += 1

                # Rearm after confirmed absence
                if self.absence_frames[animal] >= ABSENCE_FRAMES:
                    self.presence_locked[animal] = False

                continue

            # Confirm animal presence
            if self.consecutive_frames[animal] < REQUIRED_FRAMES:
                continue

            # Prevent repeated feeding
            if self.presence_locked[animal]:
                continue

            # Check feeding cooldown
            if self.cooldown_remaining(animal, now) > 0:
                continue

            # Generate feeding command
            command = {
                "action": "FEED",
                "animal": animal,
                "servo": SERVO_MAPPING[animal]
            }

            commands.append(command)

            # Record feeding request
            self.last_feeding[animal] = now
            self.presence_locked[animal] = True

        return commands