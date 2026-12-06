import unittest
from unittest.mock import Mock

import urlOpen


class UrlOpenTests(unittest.TestCase):
    def setUp(self) -> None:
        self.playwright = Mock()
        self.browser = Mock()
        self.context = Mock()
        self.page = Mock()
        self.playwright.chromium.launch.return_value = self.browser
        self.browser.new_context.return_value = self.context
        self.context.new_page.return_value = self.page

    def test_sets_chrome_window_size_and_position(self) -> None:
        config = {
            "WEB_URL": "https://example.com",
            "TIMEOUT": 30,
            "POSITION": [10, 20],
            "WINDOW_SIZE": [600, 800],
        }

        urlOpen.url_open(self.playwright, config, storage_state="state.json")

        self.playwright.chromium.launch.assert_called_once_with(
            channel="chrome",
            headless=False,
            args=["--window-size=600,800", "--window-position=10,20"],
        )
        self.browser.new_context.assert_called_once_with(
            no_viewport=True,
            storage_state="state.json",
        )
        self.page.goto.assert_called_once_with(
            "https://example.com",
            wait_until="domcontentloaded",
            timeout=30000,
        )

    def test_keeps_default_context_when_window_size_is_not_configured(self) -> None:
        config = {"WEB_URL": "https://example.com", "TIMEOUT": 30}

        urlOpen.url_open(self.playwright, config)

        self.playwright.chromium.launch.assert_called_once_with(
            channel="chrome",
            headless=False,
        )
        self.browser.new_context.assert_called_once_with()


if __name__ == "__main__":
    unittest.main()
