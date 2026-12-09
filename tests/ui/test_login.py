from __future__ import annotations

import allure
import pytest

from framework.data_loader import json_params
from framework.pages.dashboard_page import DashboardPage
from framework.pages.login_page import LoginPage

pytestmark = allure.feature("Login")


@pytest.mark.smoke
@pytest.mark.parametrize("user_id", ["standard_user", "admin"])
def test_valid_login_opens_dashboard(login_page: LoginPage, users: dict[str, dict[str, str]], user_id: str) -> None:
    user = users[user_id]
    dashboard = login_page.login_as(user["username"], user["password"])
    assert dashboard.welcome_text == f"Welcome, {user['display_name']}"
    assert dashboard.current_path == "/dashboard"


@pytest.mark.regression
@pytest.mark.parametrize("case", json_params("login_invalid.json"))
def test_invalid_login_shows_error(login_page: LoginPage, case: dict[str, str]) -> None:
    login_page.login(case["username"], case["password"])
    assert login_page.error_message == case["error"]
    assert login_page.current_path == "/login"


@pytest.mark.regression
def test_password_field_is_masked(login_page: LoginPage) -> None:
    assert login_page.password_input_type == "password"


@pytest.mark.regression
def test_login_page_title(login_page: LoginPage) -> None:
    assert login_page.title == "Login - Demo Shop"


@pytest.mark.smoke
def test_logout_returns_to_login(dashboard: DashboardPage) -> None:
    dashboard.logout()
    dashboard.wait_for_path("/login")
    assert dashboard.current_path == "/login"


@pytest.mark.regression
def test_protected_page_redirects_to_login_when_logged_out(login_page: LoginPage) -> None:
    login_page.driver.get(f"{login_page.base_url}/products")
    login_page.wait_for_path("/login")
    assert login_page.current_path == "/login"
