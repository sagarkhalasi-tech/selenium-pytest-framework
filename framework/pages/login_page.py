from __future__ import annotations

from selenium.webdriver.common.by import By

from framework.pages.base_page import BasePage
from framework.pages.dashboard_page import DashboardPage


class LoginPage(BasePage):
    PATH = "/login"
    USERNAME = (By.ID, "username")
    PASSWORD = (By.ID, "password")
    SUBMIT = (By.ID, "login-button")
    ERROR = (By.ID, "login-error")

    def login(self, username: str, password: str) -> None:
        """Fill the form and submit. Does not check the result."""
        self.type(self.USERNAME, username)
        self.type(self.PASSWORD, password)
        self.click(self.SUBMIT)

    def login_as(self, username: str, password: str) -> DashboardPage:
        self.login(username, password)
        dashboard = DashboardPage(self.driver, self.base_url, self.timeout)
        dashboard.wait_until_loaded()
        return dashboard

    @property
    def error_message(self) -> str:
        return self.text_of(self.ERROR)

    @property
    def password_input_type(self) -> str | None:
        return self.find(self.PASSWORD).get_attribute("type")
