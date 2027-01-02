"""
Beginner note (Anisha): this file is only for Vercel deployment.

Vercel is serverless, so it cannot keep my NestJS backend, Kafka and
Python CV service running all the time like Docker does. So for the
Vercel version, this one small function does the job of both backend
steps: it receives the uploaded image and runs my same Python
inference engine (demo detector) directly.

The full microservices version still runs with Docker:
    docker compose up --build
"""

import json
import sys
import time
from datetime import datetime, timezone
from email.parser import BytesParser
from email.policy import default as email_policy
from http.server import BaseHTTPRequestHandler
from pathlib import Path

# Reuse my existing CV code instead of copying it.
# The cv-service folder has a hyphen, so I add it to sys.path and
# import the `app` package from inside it.
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR / "cv-service"))

from app.detectors import DemoDetector  # noqa: E402
from app.inference import InferenceEngine  # noqa: E402
from app.preprocessing import InvalidImageError  # noqa: E402

engine = InferenceEngine(DemoDetector(), confidence_threshold=0.35)


def extract_uploaded_file(body: bytes, content_type: str):
    """Pull the uploaded image out of the multipart form data.

    The browser sends the image inside a "multipart" envelope.
    Python's email parser can open that envelope for us.
    Returns (filename, image_bytes) or (None, None).
    """
    headers = f"Content-Type: {content_type}\r\nMIME-Version: 1.0\r\n\r\n".encode()
    message = BytesParser(policy=email_policy).parsebytes(headers + body)
    for part in message.iter_parts():
        if part.get_param("name", header="content-disposition") == "file":
            return part.get_filename() or "upload", part.get_payload(decode=True)
    return None, None


class handler(BaseHTTPRequestHandler):
    """Vercel calls this class for every request to /api/analyze."""

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length)
        filename, image_bytes = extract_uploaded_file(
            body, self.headers.get("Content-Type", "")
        )
        if not image_bytes:
            return self._send_json(400, {"error": "Please upload an image"})
        try:
            result = engine.predict(image_bytes)
        except InvalidImageError as exc:
            return self._send_json(400, {"error": str(exc)})
        # Same response shape my NestJS backend returns, so the
        # React frontend works unchanged on Vercel.
        record = {
            "id": str(int(time.time() * 1000)),
            "fileName": filename,
            "createdAt": datetime.now(timezone.utc).isoformat(),
            "result": result,
            "deployedOn": "Vercel serverless function by Anisha",
        }
        return self._send_json(200, record)

    def do_GET(self):
        return self._send_json(
            200,
            {"status": "ok", "service": "visionguard-vercel", "author": "Anisha"},
        )

    def _send_json(self, status, data):
        payload = json.dumps(data).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)
