
import json
import re
import uuid

from pathlib import Path
from datetime import datetime
from urllib.parse import urlparse


class ScanReporter:

    def __init__(self, output_dir="scan_results"):

        self.output_dir = Path(output_dir)

        self.output_dir.mkdir(
            parents=True,
            exist_ok=True
        )

    def generate_scan_id(self):

        return "SCAN_" + uuid.uuid4().hex.upper()

    def generate_summary(self, result):

        elements = result["elements"]

        total_elements = len(elements)

        valid_locators = sum(
            element.get("locator_valid", False)
            for element in elements
        )

        invalid_locators = (
            total_elements - valid_locators
        )

        visible_elements = sum(
            element.get("visible", False)
            for element in elements
        )

        enabled_elements = sum(
            element.get("enabled", False)
            for element in elements
        )

        required_fields = sum(
            element.get("validation", {}).get(
                "required", False
            )
            for element in elements
        )

        locator_coverage = (
            round(
                valid_locators / total_elements * 100,
                2
            )
            if total_elements else 0
        )

        return {
            "total_elements": total_elements,
            "valid_locators": valid_locators,
            "invalid_locators": invalid_locators,
            "visible_elements": visible_elements,
            "enabled_elements": enabled_elements,
            "required_fields": required_fields,
            "total_forms": result["total_forms"],
            "locator_coverage_percentage":
                locator_coverage
        }

    def generate_filename(self, url, scan_id):

        domain = urlparse(url).hostname or "website"

        domain = re.sub(
            r"[^a-zA-Z0-9_-]",
            "_",
            domain
        )[:80]

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S_%f"
        )

        return (
            f"{domain}_scan_"
            f"{timestamp}_{scan_id}.json"
        )

    def save_report(self, result):

        scan_id = self.generate_scan_id()

        summary = self.generate_summary(result)

        report = {
            "schema_version": "1.0",
            "project_name": "BugPilot AI",
            "scan_id": scan_id,
            "scan_date": (
                datetime.now()
                .astimezone()
                .isoformat()
            ),
            "scan_summary": summary,
            "website_data": result
        }

        filename = self.generate_filename(
            result["requested_url"],
            scan_id
        )

        report_path = self.output_dir / filename

        with open(
            report_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                report,
                file,
                indent=4,
                ensure_ascii=False
            )

        return {
            "scan_id": scan_id,
            "report_path": str(report_path),
            "summary": summary
        }
