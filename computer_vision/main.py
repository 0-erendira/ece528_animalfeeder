
import cv2
import time

from config import (
    CAMERA_INDEX,
    REQUIRED_FRAMES,
    SERVO_MAPPING
)

from detector import AnimalDetector
from feeding_logic import FeedingController
from feeding_zone import FeedingZone
from event_logger import EventLogger

from mock_serial_bridge import MockSerialBridge
from communication_controller import CommunicationController
from protocol import FeederProtocol


def update_communication(
    controller,
    logger,
    servo_animals,
    now
):

    # Save previous communication states
    previous_states = controller.states.copy()

    previous_counts = (
        controller.completed_counts.copy()
    )

    # Process responses and timeouts
    controller.update(now)

    for servo_id in controller.states:

        previous = previous_states[servo_id]
        current = controller.get_state(servo_id)

        animal = servo_animals[servo_id]

        # Acknowledgment received
        if (
            previous == "WAITING_ACK"
            and current == "RUNNING"
        ):

            logger.log(
                "ACK_RECEIVED",
                animal=animal,
                servo_id=servo_id,
                details="Mock MSP432 accepted request"
            )

        # Dispensing cycle completed
        if (
            controller.completed_counts[servo_id]
            > previous_counts[servo_id]
        ):

            logger.log(
                "DONE_RECEIVED",
                animal=animal,
                servo_id=servo_id,
                details="Simulated motor cycle completed"
            )

        # Communication failure
        if previous != "ERROR" and current == "ERROR":

            logger.log(
                "COMM_ERROR",
                animal=animal,
                servo_id=servo_id,
                details=f"Failure while in {previous}"
            )


def main():

    print("[SYSTEM] Starting animal feeder...")

    # Initialize computer vision components
    detector = AnimalDetector()
    feeding = FeedingController()
    zone = FeedingZone()
    logger = EventLogger()

    # Reverse servo mapping
    servo_animals = {
        servo_id: animal
        for animal, servo_id in SERVO_MAPPING.items()
    }

    bridge = None
    controller = None
    camera = None

    try:

        # Initialize simulated serial communication
        bridge = MockSerialBridge()

        controller = CommunicationController(
            bridge
        )

        # Verify communication
        bridge.send(
            FeederProtocol.encode_ping()
        )

        response = bridge.receive_response()

        if response != {"type": "PONG"}:

            raise RuntimeError(
                "Mock MSP432 connection check failed"
            )

        print("[TX] PING")
        print("[RX] PONG")

        logger.log(
            "CONNECTION_OK",
            details="Mock MSP432 responded to PING"
        )

        # Open laptop webcam
        camera = cv2.VideoCapture(CAMERA_INDEX)

        if not camera.isOpened():

            raise RuntimeError(
                "Could not open camera"
            )

        print("[SYSTEM] Camera connected")
        print("[SYSTEM] Mock serial mode enabled")

        logger.log(
            "STARTUP",
            details="Mock serial simulation started"
        )

        while True:

            success, frame = camera.read()

            if not success:

                raise RuntimeError(
                    "Camera frame unavailable"
                )

            start = time.perf_counter()

            # Detect animals
            detections, annotated_frame = (
                detector.detect(frame)
            )

            elapsed = time.perf_counter() - start

            fps = (
                1 / elapsed
                if elapsed > 0
                else 0
            )

            now = time.monotonic()

            # Process existing communication requests
            update_communication(
                controller,
                logger,
                servo_animals,
                now
            )

            # Filter detections inside feeding zone
            eligible_detections = (
                zone.filter_detections(
                    detections,
                    frame.shape
                )
            )

            # Generate feeding decisions
            commands = feeding.update(
                eligible_detections,
                now
            )

            for command in commands:

                animal = command["animal"]
                servo_id = command["servo"]

                confidence = max(
                    (
                        detection["confidence"]
                        for detection
                        in eligible_detections
                        if detection["animal"] == animal
                    ),
                    default=None
                )

                logger.log(
                    "FEED_REQUEST",
                    animal=animal,
                    confidence=confidence,
                    servo_id=servo_id,
                    details="Animal presence confirmed"
                )

                # Send command to mock MSP432
                accepted = controller.request_feed(
                    servo_id,
                    time.monotonic()
                )

                if accepted:

                    logger.log(
                        "COMMAND_SENT",
                        animal=animal,
                        confidence=confidence,
                        servo_id=servo_id,
                        details=f"FEED,{servo_id}"
                    )

                else:

                    logger.log(
                        "FEED_REJECTED",
                        animal=animal,
                        servo_id=servo_id,
                        details=controller.get_state(
                            servo_id
                        )
                    )

                    print(
                        f"[WARNING] Servo {servo_id} "
                        "is unavailable"
                    )

            # Process newly generated acknowledgments
            update_communication(
                controller,
                logger,
                servo_animals,
                time.monotonic()
            )

            # Display detection performance
            cv2.putText(
                annotated_frame,
                f"Detection FPS: {fps:.2f}",
                (10, 25),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2
            )

            # Display feeding and communication status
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
                    time.monotonic()
                )

                state = controller.get_state(
                    servo_id
                )

                color = (
                    (0, 0, 255)
                    if state == "ERROR"
                    else (0, 255, 255)
                )

                message = (
                    f"{animal}: "
                    f"{count}/{REQUIRED_FRAMES} "
                    f"| CD: {cooldown:.1f}s "
                    f"| {state}"
                )

                cv2.putText(
                    annotated_frame,
                    message,
                    (10, 50 + index * 25),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.45,
                    color,
                    1
                )

            # Draw feeding zone
            annotated_frame = zone.draw(
                annotated_frame
            )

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
                    (
                        int(center_x),
                        int(center_y) + 20
                    ),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    color,
                    2
                )

            cv2.imshow(
                "ECE528 Animal Feeder - Mock Serial",
                annotated_frame
            )

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    except Exception as error:

        print(f"[ERROR] {error}")

        logger.log(
            "ERROR",
            details=str(error)
        )

        raise

    finally:

        # Stop simulated motors and close connection
        try:

            if bridge is not None:

                try:

                    bridge.send(
                        FeederProtocol.encode_stop_all()
                    )

                    print("[TX] STOP,ALL")

                    logger.log(
                        "STOP_ALL_SENT",
                        details="Shutdown stop request"
                    )

                finally:

                    bridge.disconnect()

        finally:

            # Release camera resources
            if camera is not None:
                camera.release()

            cv2.destroyAllWindows()

        # Display completed motor cycles
        if controller is not None:

            print("\nCOMPLETED DISPENSING CYCLES")

            for animal, servo_id in SERVO_MAPPING.items():

                count = (
                    controller.completed_counts[servo_id]
                )

                print(
                    f"{animal.capitalize()}: {count}"
                )

            logger.log(
                "SHUTDOWN",
                details=str(
                    controller.completed_counts
                )
            )

        print("[SYSTEM] Shutdown complete")


if __name__ == "__main__":
    main()
