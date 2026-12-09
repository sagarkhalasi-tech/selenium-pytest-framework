"""Explicit wait helpers. The framework never uses implicit waits or time.sleep."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from contextlib import contextmanager
from typing import TypeVar

from selenium.common.exceptions import StaleElementReferenceException, TimeoutException, WebDriverException
from selenium.webdriver.common.alert import Alert
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as ec
from selenium.webdriver.support.ui import WebDriverWait

Locator = tuple[str, str]
T = TypeVar("T")
DEFAULT_TIMEOUT = 10


def _wait(driver: WebDriver, timeout: float, poll: float = 0.25) -> WebDriverWait:
    return WebDriverWait(driver, timeout, poll_frequency=poll)


def wait_for_visible(driver: WebDriver, locator: Locator, timeout: float = DEFAULT_TIMEOUT) -> WebElement:
    return _wait(driver, timeout).until(ec.visibility_of_element_located(locator))


def wait_for_present(driver: WebDriver, locator: Locator, timeout: float = DEFAULT_TIMEOUT) -> WebElement:
    return _wait(driver, timeout).until(ec.presence_of_element_located(locator))


def wait_for_clickable(driver: WebDriver, locator: Locator, timeout: float = DEFAULT_TIMEOUT) -> WebElement:
    return _wait(driver, timeout).until(ec.element_to_be_clickable(locator))


def wait_for_invisible(driver: WebDriver, locator: Locator, timeout: float = DEFAULT_TIMEOUT) -> bool:
    return bool(_wait(driver, timeout).until(ec.invisibility_of_element_located(locator)))


def wait_for_text(driver: WebDriver, locator: Locator, text: str, timeout: float = DEFAULT_TIMEOUT) -> bool:
    return bool(_wait(driver, timeout).until(ec.text_to_be_present_in_element(locator, text)))


def wait_for_url_contains(driver: WebDriver, fragment: str, timeout: float = DEFAULT_TIMEOUT) -> bool:
    return bool(_wait(driver, timeout).until(ec.url_contains(fragment)))


def wait_for_window_count(driver: WebDriver, count: int, timeout: float = DEFAULT_TIMEOUT) -> bool:
    return bool(_wait(driver, timeout).until(ec.number_of_windows_to_be(count)))


def wait_for_alert(driver: WebDriver, timeout: float = DEFAULT_TIMEOUT) -> Alert:
    return _wait(driver, timeout).until(ec.alert_is_present())


def wait_for_frame_and_switch(driver: WebDriver, locator: Locator, timeout: float = DEFAULT_TIMEOUT) -> None:
    _wait(driver, timeout).until(ec.frame_to_be_available_and_switch_to_it(locator))


def wait_until(
    driver: WebDriver,
    condition: Callable[[WebDriver], T],
    timeout: float = DEFAULT_TIMEOUT,
    message: str = "",
) -> T:
    """Wait for any custom condition. The condition returns a truthy value when it is done."""
    return _wait(driver, timeout).until(condition, message=message)


def is_visible(driver: WebDriver, locator: Locator, timeout: float = 1) -> bool:
    """True if the element becomes visible within a short time (never raises)."""
    try:
        wait_for_visible(driver, locator, timeout)
        return True
    except TimeoutException:
        return False


@contextmanager
def expect_page_reload(driver: WebDriver, timeout: float = DEFAULT_TIMEOUT) -> Iterator[None]:
    """Use around a click that reloads the page. Waits until the old page is gone.

    This avoids a common race: reading the next page before the browser has left the old one.
    """
    old_page = driver.find_element(By.TAG_NAME, "html")
    yield

    def old_page_is_gone(_: WebDriver) -> bool:
        try:
            old_page.is_enabled()
            return False
        except StaleElementReferenceException:
            return True
        except WebDriverException as exc:  # Chrome can say this while the page is changing
            return "does not belong to the document" in str(exc)

    _wait(driver, timeout).until(old_page_is_gone)
