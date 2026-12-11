from scanner.locator_generator import LocatorGenerator
from scanner.validation_extractor import ValidationExtractor
class ElementExtractor:

    ELEMENT_SELECTOR = (
        "input:not([type='hidden']), "
        "button, "
        "a[href], "
        "select, "
        "textarea, "
        "[role='button']"
    )
    def __init__(self):

        self.locator_generator = LocatorGenerator()
        self.validation_extractor = ValidationExtractor()

    def classify_element(self, tag, element_type, role):

        if tag == "button" or role == "button":
            return "button"

        if tag == "a":
            return "link"

        if tag == "select":
            return "dropdown"

        if tag == "textarea":
            return "textarea"

        if tag == "input":

            if element_type in (
                "submit", "button", "reset", "image"
            ):
                return "button"

            if element_type == "checkbox":
                return "checkbox"

            if element_type == "radio":
                return "radio_button"

            if element_type == "file":
                return "file_upload"

            return "input_field"

        return "other"

    def extract_elements(self, page):

        elements = page.locator(
            self.ELEMENT_SELECTOR
        ).all()

        extracted_elements = []

        for index, element in enumerate(
            elements, start=1
        ):

            details = element.evaluate("""
                el => ({
                    tag: el.tagName.toLowerCase(),
                    id: el.id || "",
                    name: el.getAttribute("name") || "",
                    type: el.type ||
                          el.getAttribute("type") || "",
                    role: el.getAttribute("role") || "",
                    placeholder:
                        el.getAttribute("placeholder") || "",
                    class_name:
                        el.getAttribute("class") || "",
                    text:
                        el.tagName === "INPUT"
                        ? (
                            ["submit", "button", "reset"]
                            .includes(el.type)
                            ? el.getAttribute("value") || ""
                            : ""
                          )
                        : el.tagName === "SELECT"
                        ? ""
                        : (el.innerText || "").trim(),
                    label: el.labels
                        ? Array.from(el.labels)
                            .map(label =>
                                label.innerText.trim()
                            ).join(" ")
                        : "",
                    required: el.hasAttribute("required"),
                    aria_required:
                        el.getAttribute("aria-required") || "",
                    aria_label:
                        el.getAttribute("aria-label") || "",
                    data_test:
                        el.getAttribute("data-test") || "",
                    data_testid:
                        el.getAttribute("data-testid") || ""
                })
            """)

            details["element_id"] = (
                f"EL_{index:03d}"
            )

            details["category"] = (
                self.classify_element(
                    details["tag"],
                    details["type"],
                    details["role"]
                )
            )

            details["visible"] = element.is_visible()

            details["enabled"] = element.is_enabled()

            locator_details = (
                self.locator_generator.generate_locator(
                    page,
                    element,
                    details
                )
            )

            details.update(locator_details)

            details["validation"] = (
                self.validation_extractor
                .extract_validation(element)
            )

            extracted_elements.append(details)
        return extracted_elements
