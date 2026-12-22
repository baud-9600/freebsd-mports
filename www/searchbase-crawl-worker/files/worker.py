#!/usr/bin/env python3
"""Minimal Searchbase crawl-worker implementation using Playwright."""

import json
import os
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

import html2text
from playwright.sync_api import sync_playwright

HOST = os.environ.get("SEARCHBASE_WORKER_HOST", "0.0.0.0")
PORT = int(os.environ.get("SEARCHBASE_WORKER_PORT", "8010"))
TIMEOUT_MS = int(os.environ.get("SEARCHBASE_WORKER_TIMEOUT_MS", "30000"))
CHROME_PATH = os.environ.get("SEARCHBASE_WORKER_CHROME", "/usr/local/bin/chrome")
MAX_BODY = 65536

BROWSER = None
PLAYWRIGHT = None
CONTEXT = None
PAGE = None


def launch_browser():
    return PLAYWRIGHT.chromium.launch(
        executable_path=CHROME_PATH,
        headless=True,
        timeout=TIMEOUT_MS,
        args=["--no-sandbox", "--disable-gpu", "--disable-dev-shm-usage"],
    )


def ensure_page():
    global CONTEXT, PAGE
    if PAGE is None or PAGE.is_closed():
        CONTEXT = BROWSER.new_context()
        PAGE = CONTEXT.new_page()
    return PAGE


def reset_page():
    global CONTEXT, PAGE
    try:
        if CONTEXT is not None:
            CONTEXT.close()
    except Exception:
        pass
    CONTEXT = None
    PAGE = None


def extract(url: str, js_render: bool) -> str:
    page = ensure_page()
    page.goto(url, wait_until="load", timeout=TIMEOUT_MS)
    if js_render:
        try:
            page.wait_for_load_state("networkidle", timeout=5000)
        except Exception:
            pass
    html = page.content()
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
        global BROWSER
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
            reset_page()
            try:
                BROWSER.close()
            except Exception:
                pass
            try:
                BROWSER = launch_browser()
            except Exception:
                pass
            self.send_json(200, {"markdown": "", "success": False, "error": str(exc)[:300]})
            return
        self.send_json(200, {"markdown": markdown, "success": True, "error": ""})

    def log_message(self, fmt: str, *args) -> None:
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))
        sys.stderr.flush()


if __name__ == "__main__":
    PLAYWRIGHT = sync_playwright().start()
    BROWSER = launch_browser()
    ensure_page()
    server = HTTPServer((HOST, PORT), Handler)
    sys.stderr.write("searchbase crawl worker listening on %s:%d\n" % (HOST, PORT))
    sys.stderr.flush()
    server.serve_forever()
