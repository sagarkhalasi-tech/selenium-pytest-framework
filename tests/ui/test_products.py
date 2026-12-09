from __future__ import annotations

from typing import Any

import allure
import pytest

from framework.data_loader import csv_params, json_params
from framework.pages.products_page import ProductsPage

pytestmark = allure.feature("Products table")


@pytest.mark.smoke
def test_table_shows_all_products(products_page: ProductsPage) -> None:
    assert products_page.table.row_count == 10
    assert products_page.result_count == 10


@pytest.mark.regression
def test_default_order_is_by_name(products_page: ProductsPage) -> None:
    names = products_page.names
    assert names == sorted(names, key=str.lower)


@pytest.mark.regression
@pytest.mark.parametrize("case", json_params("sort_cases.json"))
def test_sort_by_column(products_page: ProductsPage, case: dict[str, object]) -> None:
    field = str(case["field"])
    products_page.sort_by(field, descending=bool(case["descending"]))
    columns: dict[str, list[Any]] = {
        "name": products_page.names,
        "category": products_page.categories,
        "price": products_page.prices,
        "stock": products_page.stocks,
    }
    values = columns[field]

    def sort_key(value: Any) -> Any:
        return value.lower() if isinstance(value, str) else value

    assert values == sorted(values, key=sort_key, reverse=bool(case["descending"]))


@pytest.mark.regression
@pytest.mark.parametrize("case", csv_params("products_by_category.csv"))
def test_filter_by_category(products_page: ProductsPage, case: dict[str, str]) -> None:
    products_page.filter_by_category(case["category"])
    assert products_page.table.row_count == int(case["expected_count"])
    assert set(products_page.categories) == {case["category"]}


@pytest.mark.regression
@pytest.mark.parametrize("case", csv_params("search_terms.csv"))
def test_search_by_name(products_page: ProductsPage, case: dict[str, str]) -> None:
    products_page.search(case["term"])
    expected = [n for n in case["expected_names"].split("|") if n]
    if expected:
        assert products_page.names == expected
    else:
        assert products_page.has_no_results_message()
        assert products_page.result_count == 0


@pytest.mark.regression
def test_filter_and_sort_work_together(products_page: ProductsPage) -> None:
    products_page.filter_by_category("Electronics")
    products_page.sort_by("price")
    assert products_page.prices == [24.5, 89.99, 1299.0]


@pytest.mark.smoke
def test_add_to_cart_updates_badge(products_page: ProductsPage) -> None:
    products_page.add_to_cart("Coffee Mug")
    assert products_page.navbar.cart_count == 1
    assert products_page.flash_messages == ["Coffee Mug added to cart"]
