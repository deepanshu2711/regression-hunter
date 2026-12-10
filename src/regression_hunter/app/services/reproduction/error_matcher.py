
import re
from typing import Any


class ErrorMatcher:

    def normalize(self, message: str) -> str:
        message = message.lower().strip()
        message = re.sub(r"\s+", " ", message)
        return message

    def match(
        self,
        expected_type: str,
        expected_message: str,
        actual_output: str,
    ) -> dict[str, Any]:

        output = actual_output.lower()

        normalized_expected = self.normalize(expected_message)

        type_matches = (
            expected_type.lower() in output
        )

        message_matches = (
            normalized_expected in self.normalize(actual_output)
        )

        reproduced = type_matches and message_matches

        return {
            "reproduced": reproduced,
            "expected_type": expected_type,
            "expected_message": expected_message,
            "type_matches": type_matches,
            "message_matches": message_matches,
        }

