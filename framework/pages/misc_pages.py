"""Small pages: iframe, dynamic loading and multiple windows."""

from __future__ import annotations

from selenium.webdriver.common.by import By

from framework import waits
from framework.pages.base_page import BasePage


class FramesPage(BasePage):
    PATH = "/frames"
    OUTER_TEXT = (By.ID, "outer-text")
    FRAME = (By.ID, "demo-frame")
    FRAME_HEADING = (By.ID, "frame-heading")
    FRAME_INPUT = (By.ID, "frame-input")
    FRAME_BUTTON = (By.ID, "frame-button")
    FRAME_RESULT = (By.ID, "frame-result")

    def switch_to_frame(self) -> None:
        waits.wait_for_frame_and_switch(self.driver, self.FRAME, self.timeout)

    def switch_to_main(self) -> None:
        self.driver.switch_to.default_content()

    def say_hello(self, name: str) -> str:
        """Type a name inside the iframe, click the button, return the greeting."""
        self.switch_to_frame()
        try:
            self.type(self.FRAME_INPUT, name)
            self.click(self.FRAME_BUTTON)
            waits.wait_until(
                self.driver,
                lambda d: d.find_element(*self.FRAME_RESULT).text != "",
                self.timeout,
                "iframe greeting did not appear",
            )
            return self.text_of(self.FRAME_RESULT)
        finally:
            self.switch_to_main()


class DynamicPage(BasePage):
    PATH = "/dynamic"
    START = (By.ID, "start-btn")
    LOADING = (By.ID, "loading")
    LOADED = (By.ID, "loaded-text")

    def start_loading(self) -> None:
        self.click(self.START)

    def wait_for_loaded_text(self) -> str:
        return waits.wait_for_visible(self.driver, self.LOADED, self.timeout).text

    def wait_for_spinner_gone(self) -> bool:
        return waits.wait_for_invisible(self.driver, self.LOADING, self.timeout)

    def is_loading_visible(self) -> bool:
        return self.is_visible(self.LOADING)


class WindowsPage(BasePage):
    PATH = "/windows"
    LINK = (By.ID, "new-window-link")
    ABOUT_HEADING = (By.ID, "about-heading")

    def open_new_window(self) -> str:
        """Click the link, switch to the new tab and return its heading text."""
        original = self.driver.current_window_handle
        self.click(self.LINK)
        waits.wait_for_window_count(self.driver, 2, self.timeout)
        new_handle = next(h for h in self.driver.window_handles if h != original)
        self.driver.switch_to.window(new_handle)
        return waits.wait_for_visible(self.driver, self.ABOUT_HEADING, self.timeout).text

    def close_new_window_and_return(self, original_handle: str) -> None:
        self.driver.close()
        self.driver.switch_to.window(original_handle)
