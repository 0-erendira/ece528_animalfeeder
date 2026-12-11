
import cv2
import time

from config import (
    CAMERA_INDEX,
    REQUIRED_FRAMES,
    SERVO_MAPPING,
    DISPENSE_DURATION
)

from detector import AnimalDetector
from feeding_logic import FeedingController
from virtual_servo import VirtualServoController
from feeding_zone import FeedingZone
from event_logger import EventLogger


def main():

    print("[SYSTEM] Starting animal feeder...")

    # Initialize system components
    detector = AnimalDetector()
    feeding = FeedingController()
    servos = VirtualServoController()
    zone = FeedingZone()
    logger = EventLogger()

    # Reverse mapping: servo ID -> animal
    servo_animals = {
        servo_id: animal
        for animal, servo_id in SERVO_MAPPING.items()
    }

    camera = cv2.VideoCapture(CAMERA_INDEX)

    try:

        if not camera.isOpened():
            raise RuntimeError("Could not open camera")

        print("[SYSTEM] Camera connected")
        print("[SYSTEM] Simulation mode enabled")

        logger.log(
            "STARTUP",
            details="Animal feeder simulation started"
        )

        while True:

            success, frame = camera.read()

            if not success:
                print("[ERROR] Camera frame unavailable")

                logger.log(
                    "ERROR",
                    details="Camera frame unavailable"
                )

                break

            start = time.perf_counter()

            # Detect animals
            detections, annotated_frame = (
                detector.detect(frame)
            )

            elapsed = time.perf_counter() - start
            fps = 1 / elapsed if elapsed > 0 else 0

            now = time.monotonic()

            # Record motor states before updating
            previous_states = servos.running.copy()

            # Update virtual servo timers
            servos.update(now)

            # Log motors that have stopped
            for servo_id in previous_states:

                if (
                    previous_states[servo_id]
                    and not servos.is_running(servo_id)
                ):

                    logger.log(
                        "SERVO_STOP",
                        animal=servo_animals[servo_id],
                        servo_id=servo_id,
                        details="Dispensing timer expired"
                    )

            # Filter detections inside feeding zone
            eligible_detections = zone.filter_detections(
                detections,
                frame.shape
            )

            # Process feeding decisions
            commands = feeding.update(
                eligible_detections,
                now
            )

            # Execute approved feeding requests
            for command in commands:

                animal = command["animal"]
                servo_id = command["servo"]

                # Highest eligible confidence for animal
                confidence = max(
                    (
                        detection["confidence"]
                        for detection in eligible_detections
                        if detection["animal"] == animal
                    ),
                    default=None
                )

                print(
                    f"[FEED REQUEST] "
                    f"{animal.upper()} -> Servo {servo_id}"
                )

                logger.log(
                    "FEED_REQUEST",
                    animal=animal,
                    confidence=confidence,
                    servo_id=servo_id,
                    details="Animal presence confirmed"
                )

                started = servos.dispense(
                    servo_id,
                    time.monotonic()
                )

                if started:

                    logger.log(
                        "SERVO_START",
                        animal=animal,
                        confidence=confidence,
                        servo_id=servo_id,
                        details=(
                            f"Simulated rotation for "
                            f"{DISPENSE_DURATION}s"
                        )
                    )

                else:

                    logger.log(
                        "FEED_REJECTED",
                        animal=animal,
                        servo_id=servo_id,
                        details="Servo already running"
                    )

            # Display processing speed
            cv2.putText(
                annotated_frame,
                f"Detection FPS: {fps:.2f}",
                (10, 25),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2
            )

            # Display feeding and servo status
            for index, animal in enumerate(SERVO_MAPPING):

                servo_id = SERVO_MAPPING[animal]

                count = min(
                    feeding.consecutive_frames[animal],
                    REQUIRED_FRAMES
                )

                cooldown = feeding.cooldown_remaining(
                    animal,
                    time.monotonic()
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

            # Draw feeding zone
            annotated_frame = zone.draw(annotated_frame)

            # Display animal eligibility
            for detection in detections:

                center_x, center_y = detection["center"]

                inside = zone.contains(
                    detection,
                    frame.shape
                )

                color = (
                    (0, 255, 0)
                    if inside
                    else (0, 0, 255)
                )

                status = (
                    "INSIDE ROI"
                    if inside
                    else "OUTSIDE ROI"
                )

                cv2.circle(
                    annotated_frame,
                    (int(center_x), int(center_y)),
                    5,
                    color,
                    -1
                )

                cv2.putText(
                    annotated_frame,
                    status,
                    (int(center_x), int(center_y) + 20),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    color,
                    2
                )

            cv2.imshow(
                "ECE528 Animal Feeder - Simulation",
                annotated_frame
            )

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    except Exception as error:

        logger.log(
            "ERROR",
            details=str(error)
        )

        raise

    finally:

        # Record which motors were active
        active_servos = [
            servo_id
            for servo_id in servos.running
            if servos.is_running(servo_id)
        ]

        # Stop motors and release camera first
        servos.stop_all()
        camera.release()
        cv2.destroyAllWindows()

        # Record interrupted dispensing cycles
        for servo_id in active_servos:

            logger.log(
                "SERVO_STOP",
                animal=servo_animals[servo_id],
                servo_id=servo_id,
                details="Stopped during system shutdown"
            )

        print("\nFINAL DISPENSING COUNTS")

        for animal, servo_id in SERVO_MAPPING.items():

            print(
                f"{animal.capitalize()}: "
                f"{servos.dispense_counts[servo_id]}"
            )

        logger.log(
            "SHUTDOWN",
            details=str(servos.dispense_counts)
        )

        print("[SYSTEM] Shutdown complete")


if __name__ == "__main__":
    main()
