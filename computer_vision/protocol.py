
class FeederProtocol:

    VALID_SERVOS = (1, 2)

    VALID_ERRORS = (
        "BUSY",
        "INVALID"
    )

    @staticmethod
    def encode_feed(servo_id):

        if servo_id not in FeederProtocol.VALID_SERVOS:
            raise ValueError("Invalid servo ID")

        message = f"FEED,{servo_id}\n"

        return message.encode("ascii")

    @staticmethod
    def encode_stop(servo_id):

        if servo_id not in FeederProtocol.VALID_SERVOS:
            raise ValueError("Invalid servo ID")

        message = f"STOP,{servo_id}\n"

        return message.encode("ascii")

    @staticmethod
    def encode_stop_all():

        return b"STOP,ALL\n"

    @staticmethod
    def encode_ping():

        return b"PING\n"

    @staticmethod
    def encode_command(command):

        action = command.get("action")

        if action == "FEED":

            return FeederProtocol.encode_feed(
                command["servo"]
            )

        raise ValueError("Unsupported action")

    @staticmethod
    def decode_response(data):

        # Verify complete message
        if not data.endswith(b"\n"):
            raise ValueError("Incomplete response")

        # Convert bytes into a string
        message = data.decode("ascii").rstrip("\r\n")

        parts = message.split(",")

        response_type = parts[0]

        # Connection response
        if response_type == "PONG" and len(parts) == 1:

            return {
                "type": "PONG"
            }

        # Servo acknowledgment or completion
        if response_type in ("ACK", "DONE"):

            if len(parts) != 2:
                raise ValueError("Invalid response format")

            if parts[1] not in ("1", "2"):
                raise ValueError("Invalid servo ID")

            servo_id = int(parts[1])

            return {
                "type": response_type,
                "servo": servo_id
            }

        # Error response
        if response_type == "ERR":

            if len(parts) != 2:
                raise ValueError("Invalid error format")

            if parts[1] not in FeederProtocol.VALID_ERRORS:
                raise ValueError("Unknown error code")

            return {
                "type": "ERR",
                "reason": parts[1]
            }

        raise ValueError("Unknown response")
