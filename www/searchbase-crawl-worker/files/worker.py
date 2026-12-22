#!/usr/bin/env python3
"""Minimal Searchbase crawl-worker implementation using Playwright."""

import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import html2text
from playwright.sync_api import sync_playwright

HOST = os.environ.get("SEARCHBASE_WORKER_HOST", "0.0.0.0")
PORT = int(os.environ.get("SEARCHBASE_WORKER_PORT", "8010"))
TIMEOUT_MS = int(os.environ.get("SEARCHBASE_WORKER_TIMEOUT_MS", "30000"))
MAX_BODY = 65536


def extract(url: str, js_render: bool) -> str:
    with sync_playwright() as p:
        browser = p.firefox.launch(headless=True, timeout=TIMEOUT_MS)
        try:
            page = browser.new_page()
            page.goto(url, wait_until="load", timeout=TIMEOUT_MS)
            if js_render:
                try:
                    page.wait_for_load_state("networkidle", timeout=5000)
                except Exception:
                    pass
            html = page.content()
        finally:
            browser.close()
    converter = html2text.HTML2Text()
    converter.ignore_images = True
    converter.body_width = 0
    return converter.handle(html).strip()


class Handler(BaseHTTPRequestHandler):
    server_version = "searchbase-crawl-worker"

    def send_json(self, status: int, payload: dict) -> None:
        body = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if self.path.split("?", 1)[0] == "/healthz":
            self.send_json(200, {"status": "ok"})
        else:
            self.send_json(404, {"error": "not found"})

    def do_POST(self) -> None:
        if self.path.split("?", 1)[0] != "/extract":
            self.send_json(404, {"error": "not found"})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = 0
        if length <= 0 or length > MAX_BODY:
            self.send_json(400, {"error": "invalid request body"})
            return
        try:
            data = json.loads(self.rfile.read(length))
            url = data["url"]
        except (ValueError, KeyError, TypeError):
            self.send_json(400, {"error": "invalid request body"})
            return
        if not isinstance(url, str) or not url.startswith(("http://", "https://")):
            self.send_json(200, {"markdown": "", "success": False, "error": "invalid_url"})
            return
        js_render = bool(data.get("js_render", False))
        try:
            markdown = extract(url, js_render)
        except Exception as exc:
            self.send_json(200, {"markdown": "", "success": False, "error": str(exc)[:300]})
            return
        self.send_json(200, {"markdown": markdown, "success": True, "error": ""})

    def log_message(self, fmt: str, *args) -> None:
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))
        sys.stderr.flush()


if __name__ == "__main__":
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    sys.stderr.write("searchbase crawl worker listening on %s:%d\n" % (HOST, PORT))
    sys.stderr.flush()
    server.serve_forever()
