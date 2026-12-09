from __future__ import annotations

from pathlib import Path

import allure
import pytest

from framework.data_loader import json_params
from framework.pages.upload_page import UploadPage

pytestmark = allure.feature("File upload")


@pytest.mark.smoke
@pytest.mark.parametrize("case", json_params("upload_cases.json"))
def test_upload_allowed_files(upload_page: UploadPage, tmp_path: Path, case: dict[str, object]) -> None:
    file = tmp_path / str(case["filename"])
    file.write_text(str(case["content"]))
    upload_page.upload(file)
    assert upload_page.uploaded_name == case["filename"]
    assert upload_page.uploaded_size == len(str(case["content"]).encode())
    assert upload_page.uploaded_lines == case["lines"]


@pytest.mark.regression
def test_upload_rejects_wrong_file_type(upload_page: UploadPage, tmp_path: Path) -> None:
    file = tmp_path / "malware.exe"
    file.write_bytes(b"MZ\x00\x00")
    upload_page.upload(file)
    assert upload_page.error_message == "File type not allowed. Use .txt, .csv or .json"


@pytest.mark.regression
def test_upload_without_file_shows_error(upload_page: UploadPage) -> None:
    upload_page.upload()
    assert upload_page.error_message == "Please choose a file"
