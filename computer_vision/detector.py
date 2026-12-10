from pathlib import Path
from ultralytics import YOLO
import cv2
import time

ROOT = Path(__file__).resolve().parent.parent

MODEL_PATH = ROOT / "models" / "animal_detector_v1.pt"

CONFIDENCE_THRESHOLDS = {
    "turtle": 0.85,
    "squirrel": 0.67
}

IMAGE_SIZE = 640


class AnimalDetector:

    def __init__(self):
        self.model = YOLO(str(MODEL_PATH))

    def detect(self, image):

        results = self.model.predict(
            image,
            conf=min(CONFIDENCE_THRESHOLDS.values()),
            imgsz=IMAGE_SIZE,
            device="cpu",
            verbose=False
        )

        detections = []
        accepted_indices = []

        for index, box in enumerate(results[0].boxes):

            class_id = int(box.cls.item())
            confidence = float(box.conf.item())
            animal = self.model.names[class_id]

            # Get the threshold for this animal
            threshold = CONFIDENCE_THRESHOLDS[animal]

            # Reject predictions below their threshold
            if confidence < threshold:
                continue

            x1, y1, x2, y2 = box.xyxy[0].tolist()

            accepted_indices.append(index)

            detections.append({
                "class_id": class_id,
                "animal": animal,
                "confidence": confidence,
                "bounding_box": (x1, y1, x2, y2),
                "center": (
                    (x1 + x2) / 2,
                    (y1 + y2) / 2
                )
            })

        # Only display accepted detections
        filtered_results = results[0][accepted_indices]

        return detections, filtered_results.plot()

def main():

    detector = AnimalDetector()

    image_path = ROOT / "images" / "turtle.jpg"

    image = cv2.imread(str(image_path))

    if image is None:
        raise FileNotFoundError(image_path)

    start = time.perf_counter()

    detections, annotated_image = detector.detect(image)

    elapsed = time.perf_counter() - start

    if not detections:
        print("No target animals detected.")

    for detection in detections:

        print("------------------------")
        print("Animal:", detection["animal"])
        print(f"Confidence: {detection['confidence']:.2%}")
        print("Bounding box:", detection["bounding_box"])
        print("Center:", detection["center"])

    print(f"\nProcessing time: {elapsed * 1000:.2f} ms")

    cv2.imshow("Animal Detector", annotated_image)

    cv2.waitKey(0)
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()