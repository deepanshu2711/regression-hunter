
from typing import Any
from urllib.parse import urlparse


class RequestBuilder:

    def build(
        self,
        event_payload: dict[str, Any],
        request_method: str | None = None,
        request_path: str | None = None,
    ) -> dict[str, Any]:

        request = event_payload.get("request") or {}

        url = request.get("url") or request_path
        method = request.get("method") or request_method

        if not url:
            raise ValueError("Request URL is missing")

        if not method:
            raise ValueError("Request method is missing")

        parsed_url = urlparse(url)

        if parsed_url.scheme and parsed_url.scheme not in ("http", "https"):
            raise ValueError("Unsupported request URL scheme")
        if parsed_url.scheme and not parsed_url.netloc:
            raise ValueError("Invalid absolute request URL")

        if parsed_url.netloc:
            path = parsed_url.path or "/"
            query_string = parsed_url.query
        else:
            path = parsed_url.path
            query_string = parsed_url.query

        if not path.startswith("/"):
            raise ValueError("Invalid request path")

        return {
            "method": method.upper(),
            "path": path,
            "headers": self._sanitize_headers(
                request.get("headers") or {}
            ),
            "body": request.get("data"),
            "query_string": parsed_url.query if parsed_url.netloc else "",
        }

    def _sanitize_headers(self, headers: Any) -> dict[str, str]:

        if isinstance(headers, list):
            headers = dict(headers)

        if not isinstance(headers, dict):
            return {}

        blocked_headers = {
            "authorization",
            "cookie",
            "set-cookie",
            "proxy-authorization",
            "x-api-key",
        }

        return {
            key: value
            for key, value in headers.items()
            if key.lower() not in blocked_headers
        }

