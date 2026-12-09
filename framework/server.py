"""Start the demo app in a background thread so tests can run against a real HTTP server."""

from __future__ import annotations

import socket
import threading
import time
import urllib.error
import urllib.request
from dataclasses import dataclass

from werkzeug.serving import BaseWSGIServer, make_server

from demo_app import create_app


def find_free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


@dataclass
class AppServer:
    """local_url is used by Python (requests); browser_url is used by the browser."""

    local_url: str
    browser_url: str
    managed: bool = True  # False when testing an already running site
    _server: BaseWSGIServer | None = None
    _thread: threading.Thread | None = None

    def stop(self) -> None:
        if self._server:
            self._server.shutdown()
        if self._thread:
            self._thread.join(timeout=5)


def wait_until_healthy(url: str, timeout: float = 15) -> None:
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(f"{url}/api/health", timeout=2) as response:
                if response.status == 200:
                    return
        except (urllib.error.URLError, ConnectionError, TimeoutError):
            time.sleep(0.2)
    raise RuntimeError(f"App at {url} did not become healthy in {timeout}s")


def start_app_server(browser_host: str = "127.0.0.1", bind_all: bool = False) -> AppServer:
    """Start the demo app on a free port. bind_all=True lets Docker (Grid) browsers reach it."""
    port = find_free_port()
    server = make_server("0.0.0.0" if bind_all else "127.0.0.1", port, create_app(), threaded=True)
    thread = threading.Thread(target=server.serve_forever, daemon=True, name=f"demo-app-{port}")
    thread.start()
    local_url = f"http://127.0.0.1:{port}"
    wait_until_healthy(local_url)
    return AppServer(local_url, f"http://{browser_host}:{port}", True, server, thread)
