#!/usr/bin/env python3
"""Tiny JSON API for a shared list of subdomains.

Listens on localhost only. Expose it through your reverse proxy at the path
configured as `api` in config.js (for example /api/subdomains).
"""

import json
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

DATA_FILE = "/var/lib/subdomains/subdomains.json"
API_PATH = "/api/subdomains"
MAX_ITEMS = 500


def load():
    try:
        with open(DATA_FILE, encoding="utf-8") as handle:
            data = json.load(handle)
        if isinstance(data, list):
            return [item for item in data if isinstance(item, str)][:MAX_ITEMS]
    except (OSError, ValueError):
        pass
    return []


def clean(items):
    result = []
    for item in items[:MAX_ITEMS]:
        if not isinstance(item, str):
            continue
        value = item.strip().lower()
        if not re.fullmatch(r"[a-z0-9.-]+", value):
            continue
        if value not in result:
            result.append(value)
    return result


def save(items):
    os.makedirs(os.path.dirname(DATA_FILE), exist_ok=True)
    temp = DATA_FILE + ".tmp"
    with open(temp, "w", encoding="utf-8") as handle:
        json.dump(items, handle, indent=2)
        handle.write("\n")
    os.replace(temp, DATA_FILE)


class Handler(BaseHTTPRequestHandler):
    def respond(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.split("?")[0] != API_PATH:
            self.respond(404, {"error": "not found"})
        else:
            self.respond(200, load())

    def do_POST(self):
        if self.path.split("?")[0] != API_PATH:
            self.respond(404, {"error": "not found"})
            return
        try:
            payload = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
            items = payload.get("subdomains") if isinstance(payload, dict) else payload
            if not isinstance(items, list):
                raise ValueError("expected a list")
            items = clean(items)
            save(items)
            self.respond(200, items)
        except (ValueError, TypeError, OSError):
            self.respond(400, {"error": "invalid payload"})

    def log_message(self, fmt, *args):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8766), Handler).serve_forever()
