"""Create Chrome or Firefox drivers (local or remote Selenium Grid).

Selenium Manager (built into Selenium 4) downloads the right driver, so no manual setup is needed.
"""

from __future__ import annotations

from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.remote.webdriver import WebDriver

from framework.config import Settings


def _chrome_options(settings: Settings) -> ChromeOptions:
    options = ChromeOptions()
    if settings.headless:
        options.add_argument("--headless=new")
    width, height = settings.window
    options.add_argument(f"--window-size={width},{height}")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_experimental_option("excludeSwitches", ["enable-logging"])
    options.add_experimental_option(
        "prefs", {"credentials_enable_service": False, "profile.password_manager_enabled": False}
    )
    return options


def _firefox_options(settings: Settings) -> FirefoxOptions:
    options = FirefoxOptions()
    if settings.headless:
        options.add_argument("-headless")
    width, height = settings.window
    options.add_argument(f"--width={width}")
    options.add_argument(f"--height={height}")
    return options


def create_driver(settings: Settings) -> WebDriver:
    """Return a ready driver for settings.browser (remote when settings.grid_url is set)."""
    options: ChromeOptions | FirefoxOptions
    if settings.browser == "chrome":
        options = _chrome_options(settings)
    elif settings.browser == "firefox":
        options = _firefox_options(settings)
    else:
        raise ValueError(f"Unsupported browser: {settings.browser}")

    if settings.use_grid:
        driver: WebDriver = webdriver.Remote(command_executor=settings.grid_url, options=options)
    elif settings.browser == "chrome":
        driver = webdriver.Chrome(options=options)  # type: ignore[arg-type]
    else:
        driver = webdriver.Firefox(options=options)  # type: ignore[arg-type]

    width, height = settings.window
    driver.set_window_size(width, height)
    driver.implicitly_wait(0)  # we only use explicit waits
    return driver
