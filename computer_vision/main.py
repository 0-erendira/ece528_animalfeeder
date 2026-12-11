import cv2
import time

from config import (
    CAMERA_INDEX,
    REQUIRED_FRAMES,
    SERVO_MAPPING
)

from detector import AnimalDetector
from feeding_logic import FeedingController
from virtual_servo import VirtualServoController


def main():

    print("[SYSTEM] Starting animal feeder...")

    # Initialize system components
    detector = AnimalDetector()
    feeding = FeedingController()
    servos = VirtualServoController()

    # Open laptop webcam
    camera = cv2.VideoCapture(CAMERA_INDEX)

    if not camera.isOpened():
        camera.release()
        raise RuntimeError("Could not open camera")

    print("[SYSTEM] Camera connected")
    print("[SYSTEM] Simulation mode enabled")

    try:

        while True:

            # Capture camera frame
            success, frame = camera.read()

            if not success:
                print("[ERROR] Camera frame unavailable")
                break

            start = time.perf_counter()

            # Perform animal detection
            detections, annotated_frame = (
                detector.detect(frame)
            )

            elapsed = time.perf_counter() - start

            fps = 1 / elapsed if elapsed > 0 else 0

            now = time.monotonic()

            # Update virtual servo timers
            servos.update(now)

            # Process feeding decisions
            commands = feeding.update(
                detections,
                now
            )

            # Execute approved feeding requests
            for command in commands:

                animal = command["animal"]
                servo_id = command["servo"]

                print(
                    f"[FEED REQUEST] "
                    f"{animal.upper()} -> Servo {servo_id}"
                )

                started = servos.dispense(
                    servo_id,
                    now
                )

                if not started:
                    print("[WARNING] Servo already running")

            # Display system performance
            cv2.putText(
                annotated_frame,
                f"Detection FPS: {fps:.2f}",
                (10, 25),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2
            )

            # Display animal and servo status
            for index, animal in enumerate(
                SERVO_MAPPING
            ):

                servo_id = SERVO_MAPPING[animal]

                count = min(
                    feeding.consecutive_frames[animal],
                    REQUIRED_FRAMES
                )

                cooldown = feeding.cooldown_remaining(
                    animal,
                    now
                )

                status = (
                    "ROTATING"
                    if servos.is_running(servo_id)
                    else "STOPPED"
                )

                message = (
                    f"{animal}: "
                    f"{count}/{REQUIRED_FRAMES} "
                    f"| CD: {cooldown:.1f}s "
                    f"| {status}"
                )

                cv2.putText(
                    annotated_frame,
                    message,
                    (10, 50 + index * 25),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.45,
                    (0, 255, 255),
                    1
                )

            # Display live camera feed
            cv2.imshow(
                "ECE528 Animal Feeder - Simulation",
                annotated_frame
            )

            # Exit when q is pressed
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:

        # Safe simulated shutdown
        servos.stop_all()

        camera.release()
        cv2.destroyAllWindows()

        print("\nFINAL DISPENSING COUNTS")

        for animal, servo_id in SERVO_MAPPING.items():

            print(
                f"{animal.capitalize()}: "
                f"{servos.dispense_counts[servo_id]}"
            )

        print("[SYSTEM] Shutdown complete")


if __name__ == "__main__":
    main()
