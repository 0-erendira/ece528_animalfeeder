from pathlib import Path
from detector import AnimalDetector
import cv2
import time

ROOT = Path(__file__).resolve().parent.parent

VIDEO_PATH = ROOT / "videos" / "turtle.mp4"


def main():

    # Load our custom model once
    detector = AnimalDetector()

    # use camera
    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        raise RuntimeError("Could not open video")

    try:

        while True:

            success, frame = camera.read()

            if not success:
                break

            start = time.perf_counter()

            # Reuse our detection class
            detections, annotated_frame = detector.detect(frame)

            elapsed = time.perf_counter() - start

            fps = 1 / elapsed if elapsed > 0 else 0

            # Display detected animals
            for detection in detections:

                animal = detection["animal"]
                confidence = detection["confidence"]

                print(f"{animal}: {confidence:.2%}")

            # Display processing speed
            cv2.putText(
                annotated_frame,
                f"Processing FPS: {fps:.2f}",
                (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2
            )

            cv2.imshow(
                "Animal Video Detection",
                annotated_frame
            )

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:

        camera.release()
        cv2.destroyAllWindows()


if __name__ == "__main__":
    main()