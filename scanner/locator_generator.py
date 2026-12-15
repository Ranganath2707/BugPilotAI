
class LocatorGenerator:

    def escape_css(self, page, value):

        return page.evaluate(
            "(value) => CSS.escape(value)",
            str(value)
        )

    def generate_candidates(self, page, details):

        candidates = []

        tag = details.get("tag", "")

        attributes = [
            ("id", "id"),
            ("data_testid", "data-testid"),
            ("data_test", "data-test"),
            ("name", "name"),
            ("aria_label", "aria-label"),
            ("placeholder", "placeholder")
        ]

        for key, attribute in attributes:

            value = details.get(key, "")

            if not value:
                continue

            escaped = self.escape_css(page, value)

            if key == "id":

                selector = f"#{escaped}"

            elif key == "name":

                selector = (
                    f'{tag}[name="{escaped}"]'
                )

            else:

                selector = (
                    f'[{attribute}="{escaped}"]'
                )

            candidates.append({
                "selector": selector,
                "strategy": attribute
            })

        element_type = details.get("type", "")

        if tag == "input" and element_type:

            escaped_type = self.escape_css(
                page, element_type
            )

            candidates.append({
                "selector": (
                    f'input[type="{escaped_type}"]'
                ),
                "strategy": "tag_and_type"
            })

        if tag:

            candidates.append({
                "selector": tag,
                "strategy": "tag"
            })

        return candidates

    def generate_locator(self, page, element, details):

        candidates = self.generate_candidates(
            page, details
        )

        valid_locators = []

        target = element.element_handle(timeout=3000)

        try:

            for candidate in candidates:

                selector = candidate["selector"]

                try:

                    locator = page.locator(selector)

                    if locator.count() != 1:
                        continue

                    same_element = locator.evaluate(
                        "(el, target) => el === target",
                        target,
                        timeout=3000
                    )

                    if same_element:

                        valid_locators.append(candidate)

                except Exception:

                    continue

        finally:

            target.dispose()

        if valid_locators:

            primary = valid_locators[0]

            return {
                "primary_locator": primary["selector"],
                "locator_strategy": primary["strategy"],
                "locator_valid": True,
                "alternative_locators": [
                    item["selector"]
                    for item in valid_locators[1:]
                ]
            }

        return {
            "primary_locator": None,
            "locator_strategy": None,
            "locator_valid": False,
            "alternative_locators": []
        }

