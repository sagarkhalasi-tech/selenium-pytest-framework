"""Helpers for data-driven tests: load JSON or CSV files from tests/data as pytest params."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

import pytest

DATA_DIR = Path(__file__).resolve().parent.parent / "tests" / "data"


def load_json(name: str) -> Any:
    return json.loads((DATA_DIR / name).read_text(encoding="utf-8"))


def load_csv(name: str) -> list[dict[str, str]]:
    with (DATA_DIR / name).open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def json_params(name: str, id_key: str = "id") -> list[Any]:
    """Each JSON list item becomes one pytest.param, named by item[id_key]."""
    return [pytest.param(item, id=str(item[id_key])) for item in load_json(name)]


def csv_params(name: str, id_key: str = "id") -> list[Any]:
    return [pytest.param(row, id=row[id_key]) for row in load_csv(name)]
