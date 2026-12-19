import re
from dataclasses import dataclass


@dataclass
class TestValidationResult:
    status: str
    valid: bool
    bug_detected: bool
    reason: str


class TestValidator:
    INFRASTRUCTURE_ERRORS = [
        "Validation Error:",
        "Test suite failed to run",
        "No tests found",
        "Cannot find module",
        "Cannot find package",
        "SyntaxError:",
        "ReferenceError:",
        "ModuleNotFoundError",
        "Failed to parse",
        "failed to load",
    ]

    def validate(
        self,
        test_result,
        error_match_result:dict
    ):
        if not error_match_result.get('reproduced', False):
            return TestValidationResult(
                status="INVALID_TEST",
                valid=False,
                bug_detected=False,
                reason="Original error was not reproduced.",
            )

        output = "\n".join([
            test_result.stdout or "",
            test_result.stderr or "",
        ]).strip()
        
        infrastructure_error = self._has_infrastructure_error(output)
        if infrastructure_error:
            return TestValidationResult(
                status="INVALID_TEST",
                valid=False,
                bug_detected=False,
                reason="Test execution failed due to an infrastructure or configuration error.",
            )

        if test_result.passed and test_result.exit_code == 0:
            return TestValidationResult(
                status="BUG_NOT_DETECTED",
                valid=True,
                bug_detected=False,
                reason="Regression test passed. The original bug was not detected.",
            )

        if self._is_assertion_failure(output):
            return TestValidationResult(
                status="BUG_DETECTED",
                valid=True,
                bug_detected=True,
                reason="Regression test failed due to an assertion failure. The original bug is still present.",
            )

        return TestValidationResult(
            status="INVALID_TEST",
            valid=False,
            bug_detected=False,
            reason="Test failed, but a valid assertion failure could not be identified.",
        )

    def _has_infrastructure_error(self,output:str) ->bool:
        return any(error.lower() in output.lower() for error in self.INFRASTRUCTURE_ERRORS)

    def _is_assertion_failure(self, output: str) -> bool:
        has_failed_test = bool(
            re.search(
                r"Tests:\s+\d+\s+failed(?:,|\s|$)",
                output,
                re.IGNORECASE,
            )
        )
        has_jest_assertion = (
            "expect(received)" in output.lower()
            and "expected:" in output.lower()
        )
        return has_failed_test and has_jest_assertion

