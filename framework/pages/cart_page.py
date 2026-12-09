from __future__ import annotations

from selenium.webdriver.common.by import By

from framework import waits
from framework.components.data_table import DataTable
from framework.pages.base_page import BasePage


def _money(text: str) -> float:
    return float(text.replace("$", "").replace(",", ""))


class CartPage(BasePage):
    PATH = "/cart"
    EMPTY = (By.ID, "cart-empty")
    SUBTOTAL = (By.ID, "subtotal")
    TAX = (By.ID, "tax")
    TOTAL = (By.ID, "total")
    CHECKOUT = (By.ID, "checkout-link")

    @property
    def table(self) -> DataTable:
        return DataTable(self.driver, "cart-table", self.timeout)

    def is_empty(self) -> bool:
        return self.is_visible(self.EMPTY, timeout=2)

    @property
    def item_names(self) -> list[str]:
        return [] if self.is_empty() else self.table.column_values("col-name")

    @property
    def subtotal(self) -> float:
        return _money(self.text_of(self.SUBTOTAL))

    @property
    def tax(self) -> float:
        return _money(self.text_of(self.TAX))

    @property
    def total(self) -> float:
        return _money(self.text_of(self.TOTAL))

    def set_quantity(self, product_name: str, quantity: int) -> None:
        row = self.table.row_by_text("col-name", product_name)
        field = row.find_element(By.CSS_SELECTOR, "input.qty-input")
        field.clear()
        field.send_keys(str(quantity))
        with waits.expect_page_reload(self.driver, self.timeout):
            row.find_element(By.CSS_SELECTOR, "button.update-qty").click()

    def remove(self, product_name: str) -> None:
        row = self.table.row_by_text("col-name", product_name)
        with waits.expect_page_reload(self.driver, self.timeout):
            row.find_element(By.CSS_SELECTOR, "button.remove-item").click()
        waits.wait_for_visible(self.driver, (By.CSS_SELECTOR, "[data-testid='flash']"), self.timeout)

    def line_total(self, product_name: str) -> float:
        row = self.table.row_by_text("col-name", product_name)
        return _money(row.find_element(By.CSS_SELECTOR, "td.col-line-total").text)

    def proceed_to_checkout(self) -> None:
        self.click(self.CHECKOUT)
        self.wait_for_path("/checkout")
