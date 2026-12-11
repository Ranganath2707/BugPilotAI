
from urllib.parse import urlparse
from collections import Counter

from core.browser_manager import BrowserManager
from scanner.element_extractor import ElementExtractor
from scanner.validation_extractor import ValidationExtractor


class WebsiteScanner:

    def __init__(self, headless=True):

        self.headless = headless

        self.extractor = ElementExtractor()
        self.validation_extractor = ValidationExtractor()

    def validate_url(self, url):

        parsed_url = urlparse(url)

        if parsed_url.scheme not in ("http", "https"):

            raise ValueError(
                "Only HTTP and HTTPS URLs are supported"
            )

        if not parsed_url.hostname:

            raise ValueError("Invalid website URL")

    def scan(self, url):

        self.validate_url(url)

        manager = BrowserManager(
            headless=self.headless
        )

        try:

            page = manager.start()

            print("Opening website:", url)

            response = page.goto(
                url,
                wait_until="domcontentloaded",
                timeout=30000
            )

            print("Website loaded")

            print("Extracting website elements...")

            elements = self.extractor.extract_elements(
                page
            )

            counts = Counter(
                element["category"]
                for element in elements
            )
            print("Extracting form information...")

            forms = (
                self.validation_extractor
                .extract_forms(page)
            )

            scan_result = {
                "requested_url": url,
                "current_url": page.url,
                "page_title": page.title(),

                "http_status": (
                    response.status if response else None
                ),

                "total_elements": len(elements),

                "element_counts": {
                    "input_fields": counts["input_field"],
                    "buttons": counts["button"],
                    "links": counts["link"],
                    "dropdowns": counts["dropdown"],
                    "checkboxes": counts["checkbox"],
                    "radio_buttons": counts["radio_button"],
                    "textareas": counts["textarea"],
                    "file_uploads": counts["file_upload"],
                    "other": counts["other"],
                    "forms": page.locator("form").count()
                },

                "elements": elements,

                "total_forms": len(forms),

                "forms": forms
            }

            return scan_result

        finally:

            manager.close()
