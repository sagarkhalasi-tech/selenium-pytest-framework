from __future__ import annotations

from collections.abc import Iterator
from typing import Any

import pytest
import requests

from framework.server import AppServer


class ApiClient:
    """Thin wrapper around requests.Session with a base URL and optional token."""

    def __init__(self, base_url: str) -> None:
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()

    def request(self, method: str, path: str, **kwargs: Any) -> requests.Response:
        return self.session.request(method, f"{self.base_url}{path}", timeout=10, **kwargs)

    def get(self, path: str, **kwargs: Any) -> requests.Response:
        return self.request("GET", path, **kwargs)

    def post(self, path: str, **kwargs: Any) -> requests.Response:
        return self.request("POST", path, **kwargs)

    def login(self, username: str = "standard_user", password: str = "secret123") -> str:
        response = self.post("/api/login", json={"username": username, "password": password})
        response.raise_for_status()
        token = str(response.json()["token"])
        self.session.headers["Authorization"] = f"Bearer {token}"
        return token


@pytest.fixture
def api(app_server: AppServer) -> Iterator[ApiClient]:
    client = ApiClient(app_server.local_url)
    yield client
    client.session.close()


@pytest.fixture
def auth_api(api: ApiClient) -> ApiClient:
    """API client that is already logged in as standard_user."""
    api.login()
    return api
