
from playwright.sync_api import expect
from pathlib import Path


class BrowserActions:

    def __init__(self, page):

        self.page = page

    def navigate(self, url):

        self.page.goto(url)

    def fill(self, selector, value):

        self.page.locator(selector).fill(value)

    def click(self, selector):

        self.page.locator(selector).click()

    def assert_url(self, expected_url):

        expect(self.page).to_have_url(expected_url)

    def assert_text(self, selector, expected_text):

        expect(
            self.page.locator(selector)
        ).to_contain_text(expected_text)

    def screenshot(self, path):

        Path(path).parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self.page.screenshot(path=path)
