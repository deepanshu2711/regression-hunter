
import json

from typing import Any


class Reproducer:

    def __init__(self, sandbox, port: int = 3000):
        self.sandbox = sandbox
        self.port = port

    def reproduce(self, request: dict[str, Any]) -> dict[str, Any]:

        # Convert request into JSON for Node.js
        request_json = json.dumps(request)

        # Encode JSON to avoid shell escaping problems
        import base64

        encoded_request = base64.b64encode(
            request_json.encode()
        ).decode()

        script = """
const request = JSON.parse(
    Buffer.from(process.argv[1], 'base64').toString()
);

async function main() {
    try {
        const url = new URL(
            request.path + (
                request.query_string
                    ? '?' + request.query_string
                    : ''
            ),
            `http://127.0.0.1:PORT`
        );

        const response = await fetch(url, {
            method: request.method,
            headers: request.headers,
            body: ['GET', 'HEAD'].includes(request.method)
                ? undefined
                : typeof request.body === 'string'
                    ? request.body
                    : request.body == null
                        ? undefined
                        : JSON.stringify(request.body),
            signal: AbortSignal.timeout(15000)
        });

        const body = await response.text();

        console.log(JSON.stringify({
            status_code: response.status,
            headers: Object.fromEntries(response.headers),
            body: body
        }));

    } catch (error) {
        console.log(JSON.stringify({
            error: error.message,
            error_type: error.name
        }));

        process.exitCode = 1;
    }
}

main();
"""

        script = script.replace("PORT", str(self.port))

        result = self.sandbox.execute([
            "node",
            "-e",
            script,
            encoded_request,
        ])

        if result["exit_code"] != 0:
            raise RuntimeError(
                f"Request reproduction failed: {result['stderr'] or result['stdout']}"
            )

        try:
            return json.loads(result["stdout"])
        except json.JSONDecodeError as exc:
            raise RuntimeError(
                f"Invalid response from reproducer: {result['stdout']}"
            ) from exc

