from __future__ import annotations

import allure
import pytest

from framework.pages.alerts_page import AlertsPage
from framework.pages.misc_pages import DynamicPage, FramesPage, WindowsPage


@allure.feature("JavaScript alerts")
class TestAlerts:
    @pytest.mark.smoke
    def test_simple_alert_text_and_accept(self, alerts_page: AlertsPage) -> None:
        assert alerts_page.accept_alert() == "Hello from the demo shop"
        assert alerts_page.result == "alert closed"

    @pytest.mark.regression
    @pytest.mark.parametrize(("accept", "expected"), [(True, "confirmed"), (False, "cancelled")])
    def test_confirm_accept_and_dismiss(self, alerts_page: AlertsPage, accept: bool, expected: str) -> None:
        assert alerts_page.answer_confirm(accept) == "Are you sure?"
        assert alerts_page.result == expected

    @pytest.mark.regression
    def test_prompt_with_text(self, alerts_page: AlertsPage) -> None:
        assert alerts_page.answer_prompt("Sagar") == "What is your name?"
        assert alerts_page.result == "hello Sagar"

    @pytest.mark.regression
    def test_prompt_cancelled(self, alerts_page: AlertsPage) -> None:
        alerts_page.answer_prompt(None)
        assert alerts_page.result == "prompt cancelled"


@allure.feature("Iframes")
class TestFrames:
    @pytest.mark.smoke
    def test_interact_with_element_inside_iframe(self, frames_page: FramesPage) -> None:
        assert frames_page.say_hello("Selenium") == "Hello, Selenium"

    @pytest.mark.regression
    def test_can_return_to_main_page_after_iframe(self, frames_page: FramesPage) -> None:
        frames_page.say_hello("again")
        assert frames_page.text_of(frames_page.OUTER_TEXT) == "This text is outside the iframe."

    @pytest.mark.regression
    def test_iframe_content_is_not_visible_from_main_page(self, frames_page: FramesPage) -> None:
        assert not frames_page.is_visible(frames_page.FRAME_HEADING, timeout=1)
        frames_page.switch_to_frame()
        assert frames_page.text_of(frames_page.FRAME_HEADING) == "Inside the frame"


@allure.feature("Waits")
class TestDynamicLoading:
    @pytest.mark.smoke
    def test_wait_for_element_to_appear(self, dynamic_page: DynamicPage) -> None:
        dynamic_page.start_loading()
        assert dynamic_page.wait_for_loaded_text() == "Data loaded!"

    @pytest.mark.regression
    def test_spinner_shows_then_disappears(self, dynamic_page: DynamicPage) -> None:
        dynamic_page.start_loading()
        assert dynamic_page.is_loading_visible()
        assert dynamic_page.wait_for_spinner_gone()


@allure.feature("Windows")
class TestWindows:
    @pytest.mark.regression
    def test_switch_to_new_tab_and_back(self, windows_page: WindowsPage) -> None:
        original = windows_page.driver.current_window_handle
        assert windows_page.open_new_window() == "About the Demo Shop"
        assert len(windows_page.driver.window_handles) == 2
        windows_page.close_new_window_and_return(original)
        assert windows_page.text_of(windows_page.LINK) == "Open about page in a new tab"
