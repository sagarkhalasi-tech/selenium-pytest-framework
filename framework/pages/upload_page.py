from __future__ import annotations

from pathlib import Path

from selenium.webdriver.common.by import By

from framework import waits
from framework.pages.base_page import BasePage


class UploadPage(BasePage):
    PATH = "/upload"
    FILE_INPUT = (By.ID, "file-input")
    SUBMIT = (By.ID, "upload-button")
    RESULT = (By.ID, "upload-result")
    NAME = (By.ID, "uploaded-name")
    SIZE = (By.ID, "uploaded-size")
    LINES = (By.ID, "uploaded-lines")
    ERROR = (By.ID, "upload-error")

    def choose_file(self, path: Path) -> None:
        # file inputs can be filled directly with the absolute path
        waits.wait_for_present(self.driver, self.FILE_INPUT, self.timeout).send_keys(str(path))

    def upload(self, path: Path | None = None) -> None:
        if path is not None:
            self.choose_file(path)
        self.click(self.SUBMIT)

    @property
    def uploaded_name(self) -> str:
        return self.text_of(self.NAME)

    @property
    def uploaded_size(self) -> int:
        return int(self.text_of(self.SIZE))

    @property
    def uploaded_lines(self) -> int:
        return int(self.text_of(self.LINES))

    @property
    def error_message(self) -> str:
        return self.text_of(self.ERROR)
