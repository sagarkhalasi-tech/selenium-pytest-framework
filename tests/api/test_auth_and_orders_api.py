from __future__ import annotations

import allure
import pytest

from framework.data_loader import json_params
from framework.server import AppServer
from tests.api.conftest import ApiClient

pytestmark = allure.feature("API")


@allure.story("Auth")
class TestAuth:
    @pytest.mark.smoke
    def test_login_returns_token(self, api: ApiClient) -> None:
        response = api.post("/api/login", json={"username": "admin", "password": "admin123"})
        assert response.status_code == 200
        body = response.json()
        assert body["name"] == "Admin User"
        assert len(body["token"]) == 32

    @pytest.mark.regression
    @pytest.mark.parametrize(
        ("payload", "status"),
        [
            ({"username": "admin", "password": "bad"}, 401),
            ({"username": "ghost", "password": "x"}, 401),
            ({"username": "locked_user", "password": "secret123"}, 423),
            ({"username": "admin"}, 400),
            ({}, 400),
        ],
        ids=["wrong_password", "unknown_user", "locked_user", "missing_password", "empty_body"],
    )
    def test_login_failures(self, api: ApiClient, payload: dict[str, str], status: int) -> None:
        response = api.post("/api/login", json=payload)
        assert response.status_code == status
        assert "error" in response.json()

    @pytest.mark.regression
    def test_me_requires_token(self, api: ApiClient) -> None:
        assert api.get("/api/me").status_code == 401

    @pytest.mark.regression
    def test_me_rejects_invalid_token(self, api: ApiClient) -> None:
        assert api.get("/api/me", headers={"Authorization": "Bearer not-a-real-token"}).status_code == 401

    @pytest.mark.smoke
    def test_me_returns_logged_in_user(self, auth_api: ApiClient) -> None:
        assert auth_api.get("/api/me").json() == {"username": "standard_user", "name": "Standard User"}


@allure.story("Orders")
class TestOrders:
    @pytest.mark.smoke
    def test_create_and_read_order(self, auth_api: ApiClient) -> None:
        payload = {"items": [{"product_id": 2, "quantity": 2}, {"product_id": 9, "quantity": 1}]}
        created = auth_api.post("/api/orders", json=payload)
        assert created.status_code == 201
        order = created.json()
        assert order["subtotal"] == pytest.approx(58.99)
        assert order["tax"] == pytest.approx(4.72)
        assert order["total"] == pytest.approx(63.71)

        fetched = auth_api.get(f"/api/orders/{order['id']}")
        assert fetched.status_code == 200
        assert fetched.json() == order

    @pytest.mark.regression
    def test_orders_require_token(self, api: ApiClient) -> None:
        assert api.post("/api/orders", json={"items": [{"product_id": 1, "quantity": 1}]}).status_code == 401
        assert api.get("/api/orders/1001").status_code == 401

    @pytest.mark.regression
    @pytest.mark.parametrize("case", json_params("order_invalid.json"))
    def test_invalid_orders_are_rejected(self, auth_api: ApiClient, case: dict[str, object]) -> None:
        response = auth_api.post("/api/orders", json=case["payload"])
        assert response.status_code == case["status"]
        assert case["message"] in response.json()["error"]

    @pytest.mark.regression
    def test_user_cannot_read_another_users_order(self, auth_api: ApiClient, app_server: AppServer) -> None:
        order_id = auth_api.post("/api/orders", json={"items": [{"product_id": 1, "quantity": 1}]}).json()["id"]
        other = ApiClient(app_server.local_url)
        other.login("admin", "admin123")
        assert other.get(f"/api/orders/{order_id}").status_code == 404

    @pytest.mark.regression
    def test_unknown_order_returns_404(self, auth_api: ApiClient) -> None:
        assert auth_api.get("/api/orders/424242").status_code == 404
