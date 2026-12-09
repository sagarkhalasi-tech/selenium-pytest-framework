from __future__ import annotations

from selenium.webdriver.common.by import By

from framework import waits
from framework.pages.base_page import BasePage


class OrderPage(BasePage):
    PATH = "/order"
    HEADING = (By.ID, "order-heading")
    ORDER_ID = (By.ID, "order-id")
    PAID = (By.ID, "order-paid")

    @property
    def heading(self) -> str:
        return self.text_of(self.HEADING)

    @property
    def order_id(self) -> int:
        return int(self.text_of(self.ORDER_ID))

    @property
    def total_paid(self) -> float:
        return float(self.text_of(self.PAID).replace("$", ""))


class CheckoutPage(BasePage):
    PATH = "/checkout"
    FULL_NAME = (By.ID, "full_name")
    ADDRESS = (By.ID, "address")
    COUNTRY = (By.ID, "country")
    CARD = (By.ID, "card_number")
    PLACE_ORDER = (By.ID, "place-order")
    ORDER_TOTAL = (By.ID, "order-total")

    def fill(self, full_name: str = "", address: str = "", country: str = "India", card_number: str = "") -> None:
        self.type(self.FULL_NAME, full_name)
        self.type(self.ADDRESS, address)
        self.select_by_text(self.COUNTRY, country)
        self.type(self.CARD, card_number)

    def place_order(self) -> None:
        self.click(self.PLACE_ORDER)

    def submit_valid_order(self) -> OrderPage:
        self.fill("Sagar Khalasi", "12 Test Street, Ahmedabad", "India", "4111111111111111")
        self.place_order()
        waits.wait_for_url_contains(self.driver, "/order/", self.timeout)
        return OrderPage(self.driver, self.base_url, self.timeout)

    def field_error(self, field: str) -> str:
        return self.text_of((By.ID, f"error-{field}"))

    def has_field_error(self, field: str) -> bool:
        return self.is_visible((By.ID, f"error-{field}"))

    @property
    def order_total(self) -> float:
        return float(self.text_of(self.ORDER_TOTAL).replace("$", ""))
