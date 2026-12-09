"""Settings loaded from config/environments.json and overridden by TEST_* environment variables.

Order (last one wins): file defaults -> environment variables -> pytest command line options.
"""

from __future__ import annotations

import json
import os
from collections.abc import Callable
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
CONFIG_FILE = ROOT_DIR / "config" / "environments.json"
SUPPORTED_BROWSERS = ("chrome", "firefox")


@dataclass(frozen=True)
class Settings:
    env: str = "local"
    browser: str = "chrome"
    headless: bool = True
    timeout: int = 10
    window_size: str = "1366x768"
    base_url: str = ""  # empty means: start the demo app ourselves
    grid_url: str = ""  # empty means: run the browser on this machine
    browser_app_host: str = "127.0.0.1"  # host name the browser uses to reach the demo app

    @property
    def window(self) -> tuple[int, int]:
        width, height = self.window_size.lower().split("x")
        return int(width), int(height)

    @property
    def use_grid(self) -> bool:
        return bool(self.grid_url)


def _to_bool(value: str) -> bool:
    return value.strip().lower() in ("1", "true", "yes", "on")


def load_settings(env: str | None = None, overrides: dict[str, Any] | None = None) -> Settings:
    """Build Settings for an environment name (default: $TEST_ENV or "local")."""
    env = env or os.getenv("TEST_ENV", "local")
    all_envs = json.loads(CONFIG_FILE.read_text())
    if env not in all_envs:
        raise ValueError(f"Unknown environment '{env}'. Choose one of: {', '.join(all_envs)}")
    values: dict[str, Any] = {"env": env, **all_envs[env]}

    env_vars: dict[str, tuple[str, Callable[[str], Any]]] = {
        "TEST_BROWSER": ("browser", str),
        "TEST_HEADLESS": ("headless", _to_bool),
        "TEST_TIMEOUT": ("timeout", int),
        "TEST_WINDOW_SIZE": ("window_size", str),
        "TEST_BASE_URL": ("base_url", str),
        "TEST_GRID_URL": ("grid_url", str),
        "TEST_BROWSER_APP_HOST": ("browser_app_host", str),
    }
    for name, (key, cast) in env_vars.items():
        if name in os.environ:
            values[key] = cast(os.environ[name])

    values.update({k: v for k, v in (overrides or {}).items() if v is not None})
    settings = Settings(**values)
    if settings.browser not in SUPPORTED_BROWSERS:
        raise ValueError(f"Unsupported browser '{settings.browser}'. Use one of {SUPPORTED_BROWSERS}")
    return replace(settings)
