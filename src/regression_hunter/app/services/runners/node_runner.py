import time
from regression_hunter.app.services.runners.base import ApplicationRunner



class NodeRunner(ApplicationRunner):
    def __init__(self,sandbox,port:int=3000,startup_timeout:int=30) -> None:
        self.sandbox = sandbox
        self.port = port
        self.startup_timeout = startup_timeout
        self.started = False

    def start(self):
        self.sandbox.execute_detached([
            "sh",
            "-c",
            f"HOST=0.0.0.0 PORT={self.port} npm run start "
            "> /tmp/node-app.log 2>&1 & echo $! > /tmp/node-app.pid"
        ])
        deadline = time.monotonic() + self.startup_timeout

        while time.monotonic() < deadline:
            if self.health_check():
                self.started = True
                return True
            time.sleep(1)

        logs = self.sandbox.read_file("/tmp/node-app.log")
        raise RuntimeError(
            f"Node application failed to start.\n{logs['stdout']}"
        )

    def stop(self):
        self.sandbox.execute([
            "sh",
            "-c",
            'if [ -f /tmp/node-app.pid ]; then '
            'kill -TERM "$(cat /tmp/node-app.pid)" 2>/dev/null || true; '
            'rm -f /tmp/node-app.pid; fi'
        ])

        self.started = False

    def health_check(self):
        result = self.sandbox.execute([
            "node",
            "-e",
            (
                f"fetch('http://127.0.0.1:{self.port}/', "
                "{signal: AbortSignal.timeout(2000)})"
                ".then(() => process.exit(0))"
                ".catch(() => process.exit(1))"
            )
        ])

        return result["exit_code"] == 0
