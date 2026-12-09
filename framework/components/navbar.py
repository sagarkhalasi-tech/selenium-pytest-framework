from __future__ import annotations

from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver

from framework import waits


class NavBar:
    """Top navigation bar shown on every page after login."""

    ROOT = (By.CSS_SELECTOR, "[data-testid='navbar']")
    CART_BADGE = (By.ID, "cart-badge")
    LINKS = {
        "dashboard": (By.ID, "nav-dashboard"),
        "products": (By.ID, "nav-products"),
        "cart": (By.ID, "nav-cart"),
        "upload": (By.ID, "nav-upload"),
        "alerts": (By.ID, "nav-alerts"),
        "frames": (By.ID, "nav-frames"),
        "dynamic": (By.ID, "nav-dynamic"),
        "windows": (By.ID, "nav-windows"),
        "logout": (By.ID, "nav-logout"),
    }

    def __init__(self, driver: WebDriver, timeout: float = 10) -> None:
        self.driver = driver
        self.timeout = timeout

    def is_displayed(self) -> bool:
        return waits.is_visible(self.driver, self.ROOT)

    def go_to(self, name: str) -> None:
        waits.wait_for_clickable(self.driver, self.LINKS[name], self.timeout).click()

    @property
    def cart_count(self) -> int:
        return int(waits.wait_for_visible(self.driver, self.CART_BADGE, self.timeout).text)
