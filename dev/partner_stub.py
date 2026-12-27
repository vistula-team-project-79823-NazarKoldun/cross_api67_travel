"""Stand-in for the partner application, for local development only.

Serves the agreed JSON format. Start it with: docker compose --profile stub up -d
"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer

TRIPS = [
    {
        "id": 1,
        "name": "[STUB] Weekend in Gdansk",
        "description": "Test data from dev/partner_stub.py, not a real partner.",
        "image_url": None,
        "url": "https://example.com/trips/1",
    },
    {
        "id": 2,
        "name": "[STUB] Tatra mountains",
        "description": "Test data from dev/partner_stub.py, not a real partner.",
        "image_url": None,
        "url": None,
    },
]


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        found = self.path == "/api/public/trips"
        body = json.dumps(TRIPS if found else {"detail": "Not Found"}).encode()
        self.send_response(200 if found else 404)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


HTTPServer(("0.0.0.0", 9000), Handler).serve_forever()
