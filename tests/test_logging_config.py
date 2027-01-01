import asyncio
import json
import logging
import unittest

from fastapi import Request
from starlette.responses import Response

from src.logging_config import JsonFormatter
from src.main import log_http_requests


class JsonLoggingTests(unittest.TestCase):
    def test_formatter_outputs_json_with_structured_fields(self):
        record = logging.LogRecord(
            name="src.main",
            level=logging.INFO,
            pathname=__file__,
            lineno=1,
            msg="HTTP request completed",
            args=(),
            exc_info=None,
        )
        record.request_id = "request-123"
        record.method = "GET"
        record.path = "/health"
        record.status_code = 200
        record.duration_ms = 1.25

        log_entry = json.loads(JsonFormatter().format(record))

        self.assertEqual(log_entry["message"], "HTTP request completed")
        self.assertEqual(log_entry["request_id"], "request-123")
        self.assertEqual(log_entry["status_code"], 200)
        self.assertIn("timestamp", log_entry)

    def test_http_response_includes_request_id(self):
        request = Request(
            {
                "type": "http",
                "method": "GET",
                "path": "/health",
                "headers": [],
                "query_string": b"",
                "server": ("testserver", 80),
                "client": ("testclient", 123),
                "scheme": "http",
            }
        )

        async def call_next(_request):
            return Response(status_code=200)

        response = asyncio.run(log_http_requests(request, call_next))

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.headers["X-Request-ID"])


if __name__ == "__main__":
    unittest.main()
