from __future__ import annotations

import allure
import pytest

from framework.data_loader import json_params
from framework.pages.cart_page import CartPage
from framework.pages.checkout_page import CheckoutPage
from framework.pages.dashboard_page import DashboardPage
from framework.pages.products_page import ProductsPage

pytestmark = allure.feature("Checkout")


@pytest.fixture
def cart_with_items(products_page: ProductsPage, cart_page: CartPage) -> CartPage:
    products_page.add_to_cart("Mechanical Keyboard")
    products_page.add_to_cart("Coffee Mug")
    cart_page.open()
    return cart_page


@pytest.mark.smoke
def test_full_purchase_flow(cart_with_items: CartPage, checkout_page: CheckoutPage, dashboard: DashboardPage) -> None:
    expected_total = cart_with_items.total
    cart_with_items.proceed_to_checkout()
    assert checkout_page.order_total == pytest.approx(expected_total)

    order = checkout_page.submit_valid_order()

    assert order.heading == "Thank you for your order!"
    assert order.total_paid == pytest.approx(expected_total)
    assert order.order_id >= 1001
    assert order.navbar.cart_count == 0


@pytest.mark.regression
@pytest.mark.parametrize("case", json_params("checkout_invalid.json"))
def test_checkout_validation_errors(
    cart_with_items: CartPage, checkout_page: CheckoutPage, case: dict[str, str]
) -> None:
    cart_with_items.proceed_to_checkout()
    checkout_page.fill(case["full_name"], case["address"], "Germany", case["card_number"])
    checkout_page.place_order()
    assert checkout_page.field_error(case["field"]) == case["error"]
    assert checkout_page.current_path == "/checkout"


@pytest.mark.regression
def test_form_keeps_typed_values_after_error(cart_with_items: CartPage, checkout_page: CheckoutPage) -> None:
    cart_with_items.proceed_to_checkout()
    checkout_page.fill("Asha", "5 Park Road", "Japan", "123")
    checkout_page.place_order()
    assert checkout_page.has_field_error("card_number")
    assert checkout_page.find(checkout_page.FULL_NAME).get_attribute("value") == "Asha"
    assert checkout_page.selected_text(checkout_page.COUNTRY) == "Japan"


@pytest.mark.regression
def test_checkout_with_empty_cart_goes_back_to_cart(cart_page: CartPage, checkout_page: CheckoutPage) -> None:
    checkout_page.open()
    cart_page.wait_for_path("/cart")
    assert cart_page.is_empty()
    assert "Your cart is empty" in cart_page.flash_messages


@pytest.mark.regression
def test_order_count_on_dashboard_increases(
    cart_with_items: CartPage, checkout_page: CheckoutPage, dashboard: DashboardPage
) -> None:
    cart_with_items.proceed_to_checkout()
    checkout_page.submit_valid_order()
    dashboard.open()
    assert dashboard.stat("orders") == 1
