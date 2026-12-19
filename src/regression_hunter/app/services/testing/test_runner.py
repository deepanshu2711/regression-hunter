import base64
from dataclasses import dataclass
import re
from pathlib import PurePosixPath

@dataclass
class TestExecutionResult:
    passed: bool
    exit_code: int
    stdout: str
    stderr: str
    failure_reason: str | None = None

class TestRunner:
    def __init__(self,repository_path: str = "/workspace/repository") -> None:
        self.repo_path = repository_path
        pass

    def run(
        self,
        sandbox,
        generated_test,
        project_info
    ):
        if generated_test.framework.lower() != "jest":
            raise ValueError(f"Unsupported testing framework: {generated_test.framework}")

        filename = PurePosixPath(generated_test.filename).name

        if not re.fullmatch(r"[a-zA-Z0-9_.-]+\.test\.js", filename):
            raise ValueError("Invalid generated test filename")

        test_path = f"tests/{filename}"

        encoded_source = base64.b64encode(
            generated_test.source.encode("utf-8")
        ).decode("ascii")

        command = [
            "sh",
            "-c",
            (
               "mkdir -p tests && "
               f"printf '%s' '{encoded_source}' | base64 -d > '{test_path}' && "
               "NODE_OPTIONS='--experimental-vm-modules' "
               "npm test -- --runInBand "
               f"--runTestsByPath '{test_path}'"
            ),
        ]

        result = sandbox.execute(command,self.repo_path)

        exit_code = result["exit_code"]
        stdout = result["stdout"]
        stderr = result["stderr"]

        passed = exit_code == 0
        failure_reason = None

        if not passed:
            failure_reason = (
                stderr.strip()
                or stdout.strip()
                or "Test execution failed without an error message."
            )

        return TestExecutionResult(
            passed=passed,
            exit_code=exit_code,
            stdout=stdout,
            stderr=stderr,
            failure_reason=failure_reason,
        )
