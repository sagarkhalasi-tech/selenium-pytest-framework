from __future__ import annotations

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement

from framework import waits


class DataTable:
    """A simple HTML table: read columns, rows and click sort headers."""

    def __init__(self, driver: WebDriver, table_id: str, timeout: float = 10) -> None:
        self.driver = driver
        self.root = (By.ID, table_id)
        self.timeout = timeout

    def _rows(self) -> list[WebElement]:
        waits.wait_for_visible(self.driver, self.root, self.timeout)
        return self.driver.find_elements(By.CSS_SELECTOR, f"#{self.root[1]} tbody tr")

    @property
    def row_count(self) -> int:
        return len(self._rows())

    def column_values(self, css_class: str) -> list[str]:
        """Texts of one column, in the order shown. Example: column_values("col-name")."""
        return [row.find_element(By.CSS_SELECTOR, f"td.{css_class}").text for row in self._rows()]

    def row_by_text(self, css_class: str, text: str) -> WebElement:
        for row in self._rows():
            if row.find_element(By.CSS_SELECTOR, f"td.{css_class}").text == text:
                return row
        raise LookupError(f"No row with {css_class} == {text!r}")
