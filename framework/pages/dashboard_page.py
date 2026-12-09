from __future__ import annotations

from selenium.webdriver.common.by import By

from framework import waits
from framework.pages.base_page import BasePage


class DashboardPage(BasePage):
    PATH = "/dashboard"
    WELCOME = (By.ID, "welcome")
    PRODUCTS_STAT = (By.ID, "stat-products")
    CATEGORIES_STAT = (By.ID, "stat-categories")
    ORDERS_STAT = (By.ID, "stat-orders")

    def wait_until_loaded(self) -> DashboardPage:
        waits.wait_for_visible(self.driver, self.WELCOME, self.timeout)
        return self

    @property
    def welcome_text(self) -> str:
        return self.text_of(self.WELCOME)

    def stat(self, name: str) -> int:
        locator = {
            "products": self.PRODUCTS_STAT,
            "categories": self.CATEGORIES_STAT,
            "orders": self.ORDERS_STAT,
        }[name]
        return int(self.text_of(locator))

    def logout(self) -> None:
        self.navbar.go_to("logout")
