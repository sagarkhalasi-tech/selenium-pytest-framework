from __future__ import annotations

import allure
import pytest

from framework.pages.dashboard_page import DashboardPage

pytestmark = allure.feature("Dashboard")


@pytest.mark.smoke
def test_dashboard_shows_welcome_and_navbar(dashboard: DashboardPage) -> None:
    assert dashboard.welcome_text == "Welcome, Standard User"
    assert dashboard.navbar.is_displayed()


@pytest.mark.regression
def test_dashboard_stats_match_catalog(dashboard: DashboardPage) -> None:
    assert dashboard.stat("products") == 10
    assert dashboard.stat("categories") == 4
    assert dashboard.stat("orders") == 0


@pytest.mark.regression
@pytest.mark.parametrize(
    ("link", "path", "heading"),
    [
        ("products", "/products", "Products"),
        ("cart", "/cart", "Your cart"),
        ("upload", "/upload", "File upload"),
        ("alerts", "/alerts", "JavaScript alerts"),
        ("frames", "/frames", "Iframe example"),
        ("dynamic", "/dynamic", "Dynamic loading"),
        ("windows", "/windows", "Multiple windows"),
    ],
)
def test_navbar_links_open_the_right_page(dashboard: DashboardPage, link: str, path: str, heading: str) -> None:
    dashboard.navbar.go_to(link)
    dashboard.wait_for_path(path)
    assert dashboard.text_of(("tag name", "h1")) == heading


@pytest.mark.regression
def test_cart_badge_starts_at_zero(dashboard: DashboardPage) -> None:
    assert dashboard.navbar.cart_count == 0
