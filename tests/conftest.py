"""Shared fixtures and hooks for all tests.

Fixture flow:  settings -> app_server -> driver -> page fixtures -> logged_in_dashboard
"""

from __future__ import annotations

import base64
import re
from collections.abc import Generator, Iterator
from pathlib import Path
from typing import Any

import allure
import pytest
import requests
from selenium.webdriver.remote.webdriver import WebDriver

from framework.config import ROOT_DIR, Settings, load_settings
from framework.data_loader import load_json
from framework.driver_factory import create_driver
from framework.pages.alerts_page import AlertsPage
from framework.pages.cart_page import CartPage
from framework.pages.checkout_page import CheckoutPage
from framework.pages.dashboard_page import DashboardPage
from framework.pages.login_page import LoginPage
from framework.pages.misc_pages import DynamicPage, FramesPage, WindowsPage
from framework.pages.products_page import ProductsPage
from framework.pages.upload_page import UploadPage
from framework.server import AppServer, start_app_server

SCREENSHOT_DIR = ROOT_DIR / "reports" / "screenshots"


# --------------------------------------------------------------------------- options
def pytest_addoption(parser: pytest.Parser) -> None:
    group = parser.getgroup("selenium-framework")
    group.addoption("--env", default=None, help="Environment name from config/environments.json")
    group.addoption("--browser", default=None, choices=["chrome", "firefox"], help="Browser to use")
    group.addoption("--headed", action="store_true", default=False, help="Show the browser window")
    group.addoption("--base-url", default=None, help="Test an already running site instead of the demo app")
    group.addoption("--grid-url", default=None, help="Selenium Grid URL, for example http://localhost:4444/wd/hub")


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    """Add the ui / api / unit marker automatically from the folder name."""
    for item in items:
        for folder in ("ui", "api", "unit"):
            if f"/tests/{folder}/" in str(item.path).replace("\\", "/"):
                item.add_marker(getattr(pytest.mark, folder))


# --------------------------------------------------------------------------- settings and server
@pytest.fixture(scope="session")
def settings(pytestconfig: pytest.Config) -> Settings:
    overrides: dict[str, Any] = {
        "browser": pytestconfig.getoption("--browser"),
        "base_url": pytestconfig.getoption("--base-url"),
        "grid_url": pytestconfig.getoption("--grid-url"),
        "headless": False if pytestconfig.getoption("--headed") else None,
    }
    return load_settings(pytestconfig.getoption("--env"), overrides)


@pytest.fixture(scope="session")
def app_server(settings: Settings) -> Iterator[AppServer]:
    """Start the demo app once per test session (once per worker with pytest-xdist)."""
    if settings.base_url:
        yield AppServer(settings.base_url, settings.base_url, managed=False)
        return
    server = start_app_server(settings.browser_app_host, bind_all=settings.use_grid)
    yield server
    server.stop()


@pytest.fixture(scope="session")
def base_url(app_server: AppServer) -> str:
    """URL the browser uses."""
    return app_server.browser_url


@pytest.fixture(autouse=True)
def reset_app_state(request: pytest.FixtureRequest) -> None:
    """Give each UI/API test a clean app (no old orders or tokens). Skipped for unit tests."""
    if request.node.get_closest_marker("unit"):
        return
    server: AppServer = request.getfixturevalue("app_server")
    if not server.managed:
        return  # external site: do not touch it
    requests.post(f"{server.local_url}/api/test/reset", timeout=5).raise_for_status()


# --------------------------------------------------------------------------- test data
@pytest.fixture(scope="session")
def users() -> dict[str, dict[str, str]]:
    return {u["id"]: u for u in load_json("users.json")}


@pytest.fixture
def standard_user(users: dict[str, dict[str, str]]) -> dict[str, str]:
    return users["standard_user"]


# --------------------------------------------------------------------------- browser
@pytest.fixture
def driver(settings: Settings, app_server: AppServer) -> Iterator[WebDriver]:
    """A fresh browser for every test."""
    web_driver = create_driver(settings)
    yield web_driver
    web_driver.quit()


def _page(cls: type, driver: WebDriver, base_url: str, settings: Settings) -> Any:
    return cls(driver, base_url, settings.timeout)


@pytest.fixture
def login_page(driver: WebDriver, base_url: str, settings: Settings) -> LoginPage:
    page: LoginPage = _page(LoginPage, driver, base_url, settings)
    page.open()
    return page


@pytest.fixture
def dashboard(driver: WebDriver, base_url: str, settings: Settings, standard_user: dict[str, str]) -> DashboardPage:
    """Browser already logged in as standard_user, on the dashboard."""
    login: LoginPage = _page(LoginPage, driver, base_url, settings)
    login.open()
    return login.login_as(standard_user["username"], standard_user["password"])


@pytest.fixture
def products_page(dashboard: DashboardPage) -> ProductsPage:
    page = ProductsPage(dashboard.driver, dashboard.base_url, dashboard.timeout)
    page.open()
    return page


@pytest.fixture
def cart_page(dashboard: DashboardPage) -> CartPage:
    return CartPage(dashboard.driver, dashboard.base_url, dashboard.timeout)


@pytest.fixture
def checkout_page(dashboard: DashboardPage) -> CheckoutPage:
    return CheckoutPage(dashboard.driver, dashboard.base_url, dashboard.timeout)


@pytest.fixture
def upload_page(dashboard: DashboardPage) -> UploadPage:
    page = UploadPage(dashboard.driver, dashboard.base_url, dashboard.timeout)
    page.open()
    return page


@pytest.fixture
def alerts_page(dashboard: DashboardPage) -> AlertsPage:
    page = AlertsPage(dashboard.driver, dashboard.base_url, dashboard.timeout)
    page.open()
    return page


@pytest.fixture
def frames_page(dashboard: DashboardPage) -> FramesPage:
    page = FramesPage(dashboard.driver, dashboard.base_url, dashboard.timeout)
    page.open()
    return page


@pytest.fixture
def dynamic_page(dashboard: DashboardPage) -> DynamicPage:
    page = DynamicPage(dashboard.driver, dashboard.base_url, dashboard.timeout)
    page.open()
    return page


@pytest.fixture
def windows_page(dashboard: DashboardPage) -> WindowsPage:
    page = WindowsPage(dashboard.driver, dashboard.base_url, dashboard.timeout)
    page.open()
    return page


# --------------------------------------------------------------------------- screenshot on failure
@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo[None]) -> Generator[None, Any, None]:
    """When a test fails and it used a browser, save a screenshot and attach it to the reports."""
    outcome = yield
    report = outcome.get_result()
    if report.when not in ("setup", "call") or not report.failed:
        return
    web_driver = getattr(item, "funcargs", {}).get("driver")
    if web_driver is None:
        return
    try:
        png = web_driver.get_screenshot_as_png()
    except Exception:  # browser may already be gone; never hide the real failure
        return
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
    name = re.sub(r"[^A-Za-z0-9_.-]+", "_", item.nodeid)
    (SCREENSHOT_DIR / f"{name}.png").write_bytes(png)
    allure.attach(png, name="screenshot-on-failure", attachment_type=allure.attachment_type.PNG)
    try:
        from pytest_html import extras

        report.extras = [*getattr(report, "extras", []), extras.png(base64.b64encode(png).decode())]
    except ImportError:
        pass


def screenshot_dir() -> Path:
    return SCREENSHOT_DIR
