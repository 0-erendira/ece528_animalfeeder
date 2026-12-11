import csv

from pathlib import Path
from datetime import datetime

from config import (
    LOGGING_ENABLED,
    LOG_FILE,
    SYSTEM_MODE
)


class EventLogger:

    FIELDNAMES = [
        "timestamp",
        "event",
        "animal",
        "confidence",
        "servo_id",
        "mode",
        "details"
    ]

    def __init__(
        self,
        log_file=LOG_FILE,
        enabled=LOGGING_ENABLED,
        mode=SYSTEM_MODE
    ):

        self.enabled = enabled
        self.log_file = Path(log_file)
        self.mode = mode

        if not self.enabled:
            return

        # Create the logs directory
        self.log_file.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        # Create CSV header if necessary
        if (
            not self.log_file.exists()
            or self.log_file.stat().st_size == 0
        ):

            with self.log_file.open(
                "w",
                newline="",
                encoding="utf-8"
            ) as file:

                writer = csv.DictWriter(
                    file,
                    fieldnames=self.FIELDNAMES
                )

                writer.writeheader()

    def log(
        self,
        event,
        animal="",
        confidence=None,
        servo_id="",
        details=""
    ):

        if not self.enabled:
            return

        timestamp = datetime.now().astimezone().isoformat(
            timespec="milliseconds"
        )

        record = {
            "timestamp": timestamp,
            "event": event,
            "animal": animal,
            "confidence": (
                round(confidence, 4)
                if confidence is not None
                else ""
            ),
            "servo_id": servo_id,
            "mode": self.mode,
            "details": details
        }

        # Append event to the existing CSV file
        with self.log_file.open(
            "a",
            newline="",
            encoding="utf-8"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=self.FIELDNAMES
            )

            writer.writerow(record)
