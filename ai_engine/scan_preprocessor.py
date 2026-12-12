import json
from pathlib import Path


class ScanPreprocessor:

    def load_scan_report(self, file_path):

        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(
                f"Scan report not found: {file_path}"
            )

        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)

        if "website_data" not in data:
            raise ValueError("Invalid scan report format")

        return data

    def preprocess_element(self, element):

        validation = element.get("validation", {})

        processed = {
            "element_id": element.get("element_id"),
            "category": element.get("category"),
            "tag": element.get("tag"),
            "type": element.get("type"),
            "label": element.get("label"),
            "text": element.get("text"),
            "name": element.get("name"),
            "placeholder": element.get("placeholder"),
            "locator": element.get("primary_locator"),
            "locator_valid": element.get("locator_valid"),
            "visible": element.get("visible"),
            "enabled": element.get("enabled"),
            "required": validation.get("required", False),
            "aria_required": validation.get(
                "aria_required", False
            ),
            "form_id": validation.get("form_id")
        }

        validation_rules = {}

        important_rules = [
            "min_length",
            "max_length",
            "min_value",
            "max_value",
            "step",
            "pattern",
            "readonly",
            "disabled",
            "multiple",
            "accept"
        ]

        for rule in important_rules:

            value = validation.get(rule)

            if value is not None and value != "":
                validation_rules[rule] = value

        options = validation.get("options", [])

        if options:
            validation_rules["options"] = options

        processed["validation_rules"] = validation_rules

        return {
            key: value
            for key, value in processed.items()
            if value is not None and value != ""
        }

    def preprocess_forms(self, forms):

        processed_forms = []

        for form in forms:

            processed_forms.append({
                "form_reference": form.get("form_reference"),
                "form_id": form.get("id"),
                "method": form.get("method"),
                "no_validate": form.get("no_validate", False),
                "total_controls": form.get("total_controls"),
                "required_fields": form.get("required_fields"),
                "fields": form.get("fields", [])
            })

        return processed_forms

    def preprocess(self, scan_data):

        website = scan_data["website_data"]

        elements = website.get("elements", [])

        processed_elements = [
            self.preprocess_element(element)
            for element in elements
        ]

        valid_elements = [
            element
            for element in processed_elements
            if element.get("locator_valid")
        ]

        processed_data = {
            "project_name": "BugPilot AI",
            "source_scan_id": scan_data.get("scan_id"),
            "application_name": website.get("page_title"),
            "website_url": website.get("current_url"),
            "total_detected_elements": len(elements),
            "total_usable_elements": len(valid_elements),
            "element_counts": website.get("element_counts"),
            "elements": valid_elements,
            "forms": self.preprocess_forms(
                website.get("forms", [])
            )
        }

        return processed_data

    def save_processed_report(
        self,
        processed_data,
        output_dir="processed_scans"
    ):

        directory = Path(output_dir)

        directory.mkdir(
            parents=True,
            exist_ok=True
        )

        scan_id = processed_data.get("source_scan_id")

        if not scan_id:
            raise ValueError("Source scan ID is missing")

        if not scan_id.isalnum() and not (
            scan_id.startswith("SCAN_")
            and scan_id[5:].isalnum()
        ):
            raise ValueError("Invalid scan ID")

        output_path = directory / (
            f"{scan_id}_processed.json"
        )

        with open(
            output_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                processed_data,
                file,
                indent=4,
                ensure_ascii=False
            )

        return output_path