from __future__ import annotations

import pytest

from framework.config import load_settings
from framework.data_loader import load_csv, load_json

pytestmark = pytest.mark.unit


def test_local_defaults() -> None:
    settings = load_settings("local")
    assert settings.browser == "chrome"
    assert settings.headless is True
    assert settings.use_grid is False


def test_grid_environment_has_grid_url() -> None:
    settings = load_settings("grid")
    assert settings.use_grid
    assert settings.browser_app_host == "host.docker.internal"


def test_environment_variable_overrides_file(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TEST_BROWSER", "firefox")
    monkeypatch.setenv("TEST_HEADLESS", "false")
    monkeypatch.setenv("TEST_TIMEOUT", "30")
    settings = load_settings("local")
    assert (settings.browser, settings.headless, settings.timeout) == ("firefox", False, 30)


def test_command_line_override_wins_over_environment_variable(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("TEST_BROWSER", "firefox")
    assert load_settings("local", {"browser": "chrome"}).browser == "chrome"


def test_unknown_environment_is_rejected() -> None:
    with pytest.raises(ValueError, match="Unknown environment"):
        load_settings("moon")


def test_unsupported_browser_is_rejected() -> None:
    with pytest.raises(ValueError, match="Unsupported browser"):
        load_settings("local", {"browser": "netscape"})


def test_window_size_is_parsed() -> None:
    assert load_settings("local", {"window_size": "800x600"}).window == (800, 600)


def test_data_loader_reads_json_and_csv() -> None:
    assert load_json("users.json")[0]["id"] == "standard_user"
    assert load_csv("products_by_category.csv")[0]["category"] == "Electronics"
