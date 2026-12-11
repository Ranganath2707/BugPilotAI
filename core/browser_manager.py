
from playwright.sync_api import sync_playwright


class BrowserManager:

    def __init__(self, headless=True):

        self.headless = headless
        self.playwright = None
        self.browser = None
        self.context = None
        self.page = None

    def start(self):

        self.playwright = sync_playwright().start()

        try:

            self.browser = self.playwright.chromium.launch(
                headless=self.headless
            )

            self.context = self.browser.new_context()

            self.page = self.context.new_page()

            return self.page

        except Exception:

            self.close()
            raise

    def close(self):

        try:

            if self.browser is not None:
                self.browser.close()

        finally:

            if self.playwright is not None:
                self.playwright.stop()

            self.page = None
            self.context = None
            self.browser = None
            self.playwright = None
