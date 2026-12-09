from __future__ import annotations

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.ui import Select

from framework import waits
from framework.components.navbar import NavBar

Locator = tuple[str, str]


class BasePage:
    """Common actions for every page. Child classes set PATH and add their own locators."""

    PATH = "/"

    def __init__(self, driver: WebDriver, base_url: str, timeout: float = 10) -> None:
        self.driver = driver
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.navbar = NavBar(driver, timeout)

    # navigation
    def open(self) -> BasePage:
        self.driver.get(f"{self.base_url}{self.PATH}")
        return self

    @property
    def current_path(self) -> str:
        return self.driver.current_url.replace(self.base_url, "").split("?")[0]

    # element helpers (all use explicit waits)
    def find(self, locator: Locator) -> WebElement:
        return waits.wait_for_visible(self.driver, locator, self.timeout)

    def click(self, locator: Locator) -> None:
        waits.wait_for_clickable(self.driver, locator, self.timeout).click()

    def type(self, locator: Locator, text: str) -> None:
        element = self.find(locator)
        element.clear()
        element.send_keys(text)

    def text_of(self, locator: Locator) -> str:
        return self.find(locator).text

    def is_visible(self, locator: Locator, timeout: float = 1) -> bool:
        return waits.is_visible(self.driver, locator, timeout)

    def select_by_text(self, locator: Locator, text: str) -> None:
        Select(self.find(locator)).select_by_visible_text(text)

    def selected_text(self, locator: Locator) -> str:
        return Select(self.find(locator)).first_selected_option.text

    def all_elements(self, locator: Locator) -> list[WebElement]:
        return self.driver.find_elements(*locator)

    def wait_for_path(self, path: str) -> None:
        waits.wait_for_url_contains(self.driver, path, self.timeout)

    @property
    def flash_messages(self) -> list[str]:
        return [e.text for e in self.driver.find_elements(By.CSS_SELECTOR, "[data-testid='flash']")]

    @property
    def title(self) -> str:
        return self.driver.title
