
from playwright.sync_api import expect
from pathlib import Path


class BrowserActions:

    def __init__(self, page):

        self.page = page

    # Navigation

    def navigate(self, url):

        self.page.goto(url)

    # Input Operations

    def fill(self, selector, value):

        self.page.locator(selector).fill(value)

    def clear(self, selector):

        self.page.locator(selector).clear()

    # Click Operations

    def click(self, selector):

        self.page.locator(selector).click()

    # Dropdown Operations

    def select(self, selector, value):

        self.page.locator(selector).select_option(
            value=value
        )

    # Checkbox and Radio Button Operations

    def check(self, selector):

        self.page.locator(selector).check()

    def uncheck(self, selector):

        self.page.locator(selector).uncheck()

    # Keyboard Operations

    def press(self, selector, value):

        self.page.locator(selector).press(value)

    # Assertions

    def assert_url(self, expected_url):

        expect(self.page).to_have_url(
            expected_url
        )

    def assert_text(self, selector, expected_text):

        expect(
            self.page.locator(selector)
        ).to_contain_text(expected_text)

    def assert_visible(self, selector):

        expect(
            self.page.locator(selector)
        ).to_be_visible()

    def assert_hidden(self, selector):

        expect(
            self.page.locator(selector)
        ).to_be_hidden()

    def assert_enabled(self, selector):

        expect(
            self.page.locator(selector)
        ).to_be_enabled()

    def assert_disabled(self, selector):

        expect(
            self.page.locator(selector)
        ).to_be_disabled()

    def assert_value(self, selector, value):

        expect(
            self.page.locator(selector)
        ).to_have_value(value)

    def assert_checked(self, selector):

        expect(
            self.page.locator(selector)
        ).to_be_checked()

    def assert_unchecked(self, selector):

        expect(
            self.page.locator(selector)
        ).not_to_be_checked()

    # Screenshot Evidence

    def screenshot(self, path):

        Path(path).parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self.page.screenshot(path=path)
    def assert_valid(self, selector):

        element = self.page.locator(selector)

        element.wait_for(state="attached")

        result = element.evaluate(
            "(el) => el.willValidate && el.validity.valid"
        )

        assert result is True, (
            f"Expected a valid input: {selector}"
        )

    def assert_invalid(self, selector):

        element = self.page.locator(selector)

        element.wait_for(state="attached")

        result = element.evaluate(
            "(el) => el.willValidate && !el.validity.valid"
        )

        assert result is True, (
            f"Expected an invalid input: {selector}"
        )