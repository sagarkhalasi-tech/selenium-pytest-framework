from __future__ import annotations

import allure
import pytest

from framework.data_loader import csv_params
from tests.api.conftest import ApiClient

pytestmark = [allure.feature("API"), allure.story("Products")]


@pytest.mark.smoke
def test_health_endpoint(api: ApiClient) -> None:
    response = api.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok", "version": "1.0.0"}
    assert response.headers["Content-Type"] == "application/json"


@pytest.mark.smoke
def test_list_products_returns_all_items_with_expected_fields(api: ApiClient) -> None:
    body = api.get("/api/products").json()
    assert body["count"] == len(body["items"]) == 10
    for item in body["items"]:
        assert set(item) == {"id", "name", "category", "price", "stock"}
        assert item["price"] > 0
        assert item["stock"] >= 0


@pytest.mark.regression
@pytest.mark.parametrize("case", csv_params("products_by_category.csv"))
def test_filter_by_category(api: ApiClient, case: dict[str, str]) -> None:
    body = api.get("/api/products", params={"category": case["category"]}).json()
    assert body["count"] == int(case["expected_count"])
    assert {i["category"] for i in body["items"]} == {case["category"]}


@pytest.mark.regression
@pytest.mark.parametrize("order", ["asc", "desc"])
def test_sort_by_price(api: ApiClient, order: str) -> None:
    prices = [i["price"] for i in api.get("/api/products", params={"sort": "price", "order": order}).json()["items"]]
    assert prices == sorted(prices, reverse=(order == "desc"))


@pytest.mark.regression
def test_search_is_case_insensitive(api: ApiClient) -> None:
    names = [i["name"] for i in api.get("/api/products", params={"q": "LAMP"}).json()["items"]]
    assert names == ["Desk Lamp"]


@pytest.mark.regression
def test_get_single_product(api: ApiClient) -> None:
    response = api.get("/api/products/2")
    assert response.status_code == 200
    assert response.json()["name"] == "Wireless Mouse"


@pytest.mark.regression
@pytest.mark.parametrize("product_id", [0, 11, 9999])
def test_unknown_product_returns_404(api: ApiClient, product_id: int) -> None:
    response = api.get(f"/api/products/{product_id}")
    assert response.status_code == 404
    assert response.json() == {"error": "Product not found"}


@pytest.mark.regression
def test_ui_and_api_show_the_same_catalog(api: ApiClient) -> None:
    """Contract check: names from the API match the demo data used by UI tests."""
    names = {i["name"] for i in api.get("/api/products").json()["items"]}
    assert {"Laptop Pro 14", "Coffee Mug", "Clean Code"} <= names
