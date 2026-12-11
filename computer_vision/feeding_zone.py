
import cv2

from config import (
    ROI_ENABLED,
    FEEDING_ZONE
)


class FeedingZone:

    def __init__(self):

        self.enabled = ROI_ENABLED
        self.zone = FEEDING_ZONE.copy()

    def get_bounds(self, image_shape):

        height, width = image_shape[:2]

        x_min = round(self.zone["x_min"] * width)
        y_min = round(self.zone["y_min"] * height)

        x_max = round(self.zone["x_max"] * width)
        y_max = round(self.zone["y_max"] * height)

        return x_min, y_min, x_max, y_max

    def contains(self, detection, image_shape):

        if not self.enabled:
            return True

        x_min, y_min, x_max, y_max = (
            self.get_bounds(image_shape)
        )

        center_x, center_y = detection["center"]

        return (
            x_min <= center_x <= x_max
            and
            y_min <= center_y <= y_max
        )

    def filter_detections(
        self, detections, image_shape
    ):

        return [
            detection
            for detection in detections
            if self.contains(detection, image_shape)
        ]

    def draw(self, image):

        if not self.enabled:
            return image

        x_min, y_min, x_max, y_max = (
            self.get_bounds(image.shape)
        )

        # Draw feeding zone
        cv2.rectangle(
            image,
            (x_min, y_min),
            (x_max, y_max),
            (0, 255, 0),
            2
        )

        # Display zone label
        cv2.putText(
            image,
            "FEEDING ZONE",
            (x_min, max(20, y_min - 10)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            (0, 255, 0),
            2
        )

        return image
