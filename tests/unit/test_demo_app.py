"""Fast checks of the demo app with the Flask test client (no browser)."""

from __future__ import annotations

import pytest
from flask.testing import FlaskClient

from demo_app.app import calc_totals, find_product, query_products

pytestmark = pytest.mark.unit


def test_root_redirects_to_login(client: FlaskClient) -> None:
    response = client.get("/")
    assert response.status_code == 302
    assert response.headers["Location"].endswith("/login")


@pytest.mark.parametrize("path", ["/dashboard", "/products", "/cart", "/checkout", "/upload", "/alerts"])
def test_protected_pages_redirect_when_logged_out(client: FlaskClient, path: str) -> None:
    response = client.get(path)
    assert response.status_code == 302
    assert "/login" in response.headers["Location"]


def test_login_success_opens_dashboard(client: FlaskClient) -> None:
    response = client.post("/login", data={"username": "standard_user", "password": "secret123"}, follow_redirects=True)
    assert b"Welcome, Standard User" in response.data


def test_login_wrong_password_shows_error(client: FlaskClient) -> None:
    response = client.post("/login", data={"username": "admin", "password": "nope"})
    assert b"Invalid username or password" in response.data


def test_products_page_lists_all_rows(logged_in_client: FlaskClient) -> None:
    response = logged_in_client.get("/products")
    assert response.data.count(b'data-testid="product-row"') == 10


def test_add_to_cart_and_checkout(logged_in_client: FlaskClient) -> None:
    logged_in_client.post("/cart/add/2")
    response = logged_in_client.post(
        "/checkout",
        data={
            "full_name": "A B",
            "address": "1 Main St",
            "country": "India",
            "card_number": "4111111111111111",
        },
        follow_redirects=True,
    )
    assert b"Thank you for your order" in response.data


def test_api_health(client: FlaskClient) -> None:
    assert client.get("/api/health").get_json() == {"status": "ok", "version": "1.0.0"}


def test_query_products_sort_by_price_desc() -> None:
    prices = [p["price"] for p in query_products(sort="price", order="desc")]
    assert prices == sorted(prices, reverse=True)


def test_query_products_unknown_sort_falls_back_to_name() -> None:
    names = [p["name"].lower() for p in query_products(sort="bogus")]
    assert names == sorted(names)


def test_calc_totals_adds_8_percent_tax() -> None:
    product = find_product(2)
    assert product is not None
    assert calc_totals([(product, 2)]) == {"subtotal": 49.0, "tax": 3.92, "total": 52.92}
