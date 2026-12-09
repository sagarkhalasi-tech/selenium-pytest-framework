"""Checks for the framework's own wait helpers."""

from __future__ import annotations

import pytest
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By

from framework import waits
from framework.pages.misc_pages import DynamicPage


@pytest.mark.regression
def test_wait_for_visible_times_out_for_missing_element(dynamic_page: DynamicPage) -> None:
    with pytest.raises(TimeoutException):
        waits.wait_for_visible(dynamic_page.driver, (By.ID, "does-not-exist"), timeout=1)


@pytest.mark.regression
def test_is_visible_returns_false_instead_of_raising(dynamic_page: DynamicPage) -> None:
    assert dynamic_page.is_visible((By.ID, "does-not-exist"), timeout=1) is False


@pytest.mark.regression
def test_wait_for_text_and_custom_condition(dynamic_page: DynamicPage) -> None:
    dynamic_page.start_loading()
    assert waits.wait_for_text(dynamic_page.driver, dynamic_page.LOADED, "loaded")
    assert waits.wait_until(
        dynamic_page.driver,
        lambda d: d.find_element(By.ID, "start-btn").get_attribute("disabled") == "true",
        message="button should be disabled",
    )
