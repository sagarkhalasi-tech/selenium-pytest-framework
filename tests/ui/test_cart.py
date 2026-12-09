from __future__ import annotations

import allure
import pytest

from framework.pages.cart_page import CartPage
from framework.pages.products_page import ProductsPage

pytestmark = allure.feature("Cart")


def _fill_cart(products_page: ProductsPage, *names: str) -> None:
    for name in names:
        products_page.add_to_cart(name)


@pytest.mark.smoke
def test_empty_cart_message(cart_page: CartPage) -> None:
    cart_page.open()
    assert cart_page.is_empty()


@pytest.mark.smoke
def test_cart_lists_added_products(products_page: ProductsPage, cart_page: CartPage) -> None:
    _fill_cart(products_page, "Wireless Mouse", "Desk Lamp")
    cart_page.open()
    assert sorted(cart_page.item_names) == ["Desk Lamp", "Wireless Mouse"]


@pytest.mark.regression
def test_totals_include_8_percent_tax(products_page: ProductsPage, cart_page: CartPage) -> None:
    _fill_cart(products_page, "Wireless Mouse", "Coffee Mug")
    cart_page.open()
    assert cart_page.subtotal == pytest.approx(34.49)
    assert cart_page.tax == pytest.approx(2.76)
    assert cart_page.total == pytest.approx(37.25)


@pytest.mark.regression
@pytest.mark.parametrize(("quantity", "expected_line_total"), [(1, 9.99), (3, 29.97), (10, 99.9)])
def test_change_quantity_updates_line_total(
    products_page: ProductsPage, cart_page: CartPage, quantity: int, expected_line_total: float
) -> None:
    _fill_cart(products_page, "Coffee Mug")
    cart_page.open()
    cart_page.set_quantity("Coffee Mug", quantity)
    assert cart_page.line_total("Coffee Mug") == pytest.approx(expected_line_total)
    assert cart_page.navbar.cart_count == quantity


@pytest.mark.regression
def test_quantity_is_limited_by_stock(products_page: ProductsPage, cart_page: CartPage) -> None:
    _fill_cart(products_page, "Laptop Pro 14")  # only 8 in stock
    cart_page.open()
    cart_page.set_quantity("Laptop Pro 14", 50)
    assert cart_page.navbar.cart_count == 8


@pytest.mark.regression
def test_remove_item_from_cart(products_page: ProductsPage, cart_page: CartPage) -> None:
    _fill_cart(products_page, "Clean Code", "Rain Jacket")
    cart_page.open()
    cart_page.remove("Clean Code")
    assert cart_page.item_names == ["Rain Jacket"]
    assert cart_page.navbar.cart_count == 1


@pytest.mark.regression
def test_removing_last_item_shows_empty_cart(products_page: ProductsPage, cart_page: CartPage) -> None:
    _fill_cart(products_page, "Clean Code")
    cart_page.open()
    cart_page.remove("Clean Code")
    assert cart_page.is_empty()


@pytest.mark.regression
def test_same_product_added_twice_increases_quantity(products_page: ProductsPage) -> None:
    _fill_cart(products_page, "Coffee Mug", "Coffee Mug")
    assert products_page.navbar.cart_count == 2
