from __future__ import annotations

import re
from urllib.parse import parse_qs, urlparse

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver

from framework import waits
from framework.components.data_table import DataTable
from framework.pages.base_page import BasePage


class ProductsPage(BasePage):
    PATH = "/products"
    SEARCH = (By.ID, "search-input")
    CATEGORY = (By.ID, "category-filter")
    APPLY = (By.ID, "apply-filter")
    NO_RESULTS = (By.ID, "no-results")
    RESULT_COUNT = (By.ID, "result-count")
    ROWS = (By.CSS_SELECTOR, "[data-testid='product-row']")

    def __init__(self, driver: WebDriver, base_url: str, timeout: float = 10) -> None:
        super().__init__(driver, base_url, timeout)
        self.table = DataTable(self.driver, "products-table", self.timeout)

    def filter_by_category(self, category: str) -> None:
        self.select_by_text(self.CATEGORY, category)
        with waits.expect_page_reload(self.driver, self.timeout):
            self.click(self.APPLY)

    def search(self, text: str) -> None:
        self.type(self.SEARCH, text)
        with waits.expect_page_reload(self.driver, self.timeout):
            self.click(self.APPLY)

    def sort_by(self, field: str, descending: bool = False) -> None:
        """Click the column header (once or twice) until the table has the wanted order."""
        wanted = "desc" if descending else "asc"
        self._click_sort_header(field)
        if self.current_order != wanted:
            self._click_sort_header(field)

    def _click_sort_header(self, field: str) -> None:
        with waits.expect_page_reload(self.driver, self.timeout):
            self.click((By.ID, f"sort-{field}"))

    @property
    def current_order(self) -> str:
        return parse_qs(urlparse(self.driver.current_url).query).get("order", ["asc"])[0]

    def add_to_cart(self, product_name: str) -> None:
        row = self.table.row_by_text("col-name", product_name)
        with waits.expect_page_reload(self.driver, self.timeout):
            row.find_element(By.CSS_SELECTOR, "button.add-to-cart").click()
        waits.wait_for_visible(self.driver, (By.CSS_SELECTOR, "[data-testid='flash']"), self.timeout)

    @property
    def names(self) -> list[str]:
        return self.table.column_values("col-name")

    @property
    def categories(self) -> list[str]:
        return self.table.column_values("col-category")

    @property
    def prices(self) -> list[float]:
        return [float(p.replace("$", "")) for p in self.table.column_values("col-price")]

    @property
    def stocks(self) -> list[int]:
        return [int(s) for s in self.table.column_values("col-stock")]

    @property
    def result_count(self) -> int:
        match = re.match(r"(\d+)", self.text_of(self.RESULT_COUNT))
        return int(match.group(1)) if match else -1

    def has_no_results_message(self) -> bool:
        return self.is_visible(self.NO_RESULTS)
