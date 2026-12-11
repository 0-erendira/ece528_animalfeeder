import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

sys.path.insert(
    0,
    str(ROOT / "computer_vision")
)

from feeding_zone import FeedingZone


class TestFeedingZone(unittest.TestCase):

    def setUp(self):

        self.zone = FeedingZone()

        self.zone.enabled = True

        self.zone.zone = {
            "x_min": 0.25,
            "y_min": 0.35,
            "x_max": 0.75,
            "y_max": 0.90
        }

        # Simulated 640 x 480 image
        self.image_shape = (480, 640, 3)

    # TEST 1: Correct pixel boundaries
    def test_bounds(self):

        self.assertEqual(
            self.zone.get_bounds(self.image_shape),
            (160, 168, 480, 432)
        )

    # TEST 2: Animal inside the feeding zone
    def test_inside(self):

        detection = {
            "animal": "turtle",
            "confidence": 0.95,
            "center": (320, 300)
        }

        self.assertTrue(
            self.zone.contains(
                detection,
                self.image_shape
            )
        )

    # TEST 3: Animal outside the feeding zone
    def test_outside(self):

        detection = {
            "animal": "squirrel",
            "confidence": 0.92,
            "center": (50, 50)
        }

        self.assertFalse(
            self.zone.contains(
                detection,
                self.image_shape
            )
        )

    # TEST 4: Animal on the boundary
    def test_boundary(self):

        detection = {
            "center": (160, 168)
        }

        self.assertTrue(
            self.zone.contains(
                detection,
                self.image_shape
            )
        )

    # TEST 5: Multiple detections
    def test_filter_detections(self):

        detections = [
            {
                "animal": "turtle",
                "center": (320, 300)
            },
            {
                "animal": "squirrel",
                "center": (50, 50)
            }
        ]

        accepted = self.zone.filter_detections(
            detections,
            self.image_shape
        )

        self.assertEqual(len(accepted), 1)

        self.assertEqual(
            accepted[0]["animal"],
            "turtle"
        )

    # TEST 6: Different image resolution
    def test_different_resolution(self):

        image_shape = (720, 1280, 3)

        self.assertEqual(
        self.zone.get_bounds(image_shape),
        (320, 252, 960, 648)
    )

    # TEST 7: Disable ROI
    def test_disabled_roi(self):

        self.zone.enabled = False

        detection = {
            "center": (50, 50)
        }

        self.assertTrue(
            self.zone.contains(
                detection,
                self.image_shape
            )
        )

    # TEST 8: No detections
    def test_empty_detections(self):

        self.assertEqual(
            self.zone.filter_detections(
                [],
                self.image_shape
            ),
            []
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
