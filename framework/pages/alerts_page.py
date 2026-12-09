from __future__ import annotations

from selenium.webdriver.common.by import By

from framework import waits
from framework.pages.base_page import BasePage


class AlertsPage(BasePage):
    PATH = "/alerts"
    ALERT_BTN = (By.ID, "alert-btn")
    CONFIRM_BTN = (By.ID, "confirm-btn")
    PROMPT_BTN = (By.ID, "prompt-btn")
    RESULT = (By.ID, "alert-result")

    @property
    def result(self) -> str:
        return self.text_of(self.RESULT)

    def accept_alert(self) -> str:
        """Open the simple alert, return its text and accept it."""
        self.click(self.ALERT_BTN)
        alert = waits.wait_for_alert(self.driver, self.timeout)
        text = alert.text
        alert.accept()
        return text

    def answer_confirm(self, accept: bool) -> str:
        self.click(self.CONFIRM_BTN)
        alert = waits.wait_for_alert(self.driver, self.timeout)
        text = alert.text
        alert.accept() if accept else alert.dismiss()
        return text

    def answer_prompt(self, text: str | None) -> str:
        """Type text in the prompt and accept it. Pass None to cancel the prompt."""
        self.click(self.PROMPT_BTN)
        alert = waits.wait_for_alert(self.driver, self.timeout)
        question = alert.text
        if text is None:
            alert.dismiss()
        else:
            alert.send_keys(text)
            alert.accept()
        return question
