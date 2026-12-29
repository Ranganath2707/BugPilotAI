
import json
import re
import logging

from pathlib import Path


logger = logging.getLogger(__name__)

PROJECT_ROOT = Path(__file__).resolve().parents[3]


class GenerationHistoryService:

    REPORT_TYPES = {
        "scenarios": {
            "folder": "generated_scenarios",
            "suffix": "_scenarios.json",
            "pattern": r"GEN_[A-F0-9]{32}",
            "id_field": "generation_id",
            "items_field": "test_scenarios"
        },
        "test-data": {
            "folder": "generated_test_data",
            "suffix": "_test_data.json",
            "pattern": r"TDGEN_[A-F0-9]{32}",
            "id_field": "generation_id",
            "items_field": "fields"
        },
        "test-cases": {
            "folder": "generated_test_cases",
            "suffix": "_test_cases.json",
            "pattern": r"TCGEN_[A-F0-9]{32}",
            "id_field": "generation_id",
            "items_field": "test_cases"
        },
        "coverage": {
            "folder": "coverage_reports",
            "suffix": "_report.json",
            "pattern": r"COV_[A-F0-9]{32}",
            "id_field": "coverage_id",
            "items_field": "covered_scenarios"
        }
    }

    def get_config(self, report_type):

        config = self.REPORT_TYPES.get(report_type)

        if config is None:
            raise ValueError("Invalid report type.")

        return config

    def get_report(self, report_type, generation_id):

        config = self.get_config(report_type)

        if not re.fullmatch(
            config["pattern"],
            generation_id
        ):
            raise ValueError("Invalid generation ID.")

        folder = (
            PROJECT_ROOT / config["folder"]
        ).resolve()

        file_path = (
            folder /
            f'{generation_id}{config["suffix"]}'
        ).resolve()

        if file_path.parent != folder:
            raise ValueError("Invalid report path.")

        if not file_path.is_file():
            raise FileNotFoundError(
                "Generation report not found."
            )

        with file_path.open(
            "r",
            encoding="utf-8"
        ) as file:

            report = json.load(file)

        if not isinstance(report, dict):
            raise ValueError("Invalid report format.")

        if report.get(config["id_field"]) != generation_id:
            raise ValueError("Generation ID mismatch.")

        if not isinstance(
            report.get(config["items_field"]),
            list
        ):
            raise ValueError("Invalid report items.")

        return report

    def build_metadata(self, report_type, report):

        config = self.get_config(report_type)

        items = report.get(
            config["items_field"],
            []
        )

        summary = report.get("summary") or {}

        return {
            "report_type": report_type,

            "generation_id": report.get(
                config["id_field"]
            ),

            "application_name": report.get(
                "application_name"
            ),

            "source_scan_id": report.get(
                "source_scan_id"
            ),

            "source_scenario_generation_id": report.get(
                "source_scenario_generation_id"
            ),

            "source_test_case_generation_id": report.get(
                "source_test_case_generation_id"
            ),

            "source_test_data_generation_id": report.get(
                "source_test_data_generation_id"
            ),

            "website_url": (
                report.get("website_url")
                or report.get("base_url")
            ),

            "generated_at": report.get(
                "generated_at"
            ),

            "review_status": report.get(
                "review_status"
            ),

            "project_id": report.get(
                "project_id"
            ),

            "item_count": (
                summary.get("total_test_data", 0)
                if report_type == "test-data"
                else len(items)
            )
        }

    def list_reports(self, report_type):

        config = self.get_config(report_type)

        folder = PROJECT_ROOT / config["folder"]

        if not folder.is_dir():
            return []

        reports = []

        files = folder.glob(
            f'*{config["suffix"]}'
        )

        for file_path in files:

            try:

                generation_id = (
                    file_path.name.removesuffix(
                        config["suffix"]
                    )
                )

                report = self.get_report(
                    report_type,
                    generation_id
                )

                metadata = self.build_metadata(
                    report_type,
                    report
                )

                reports.append(metadata)

            except (
                ValueError,
                OSError,
                TypeError
            ):

                logger.warning(
                    "Skipping invalid generation report: %s",
                    file_path.name
                )

        reports.sort(
            key=lambda report: (
                report.get("generated_at") or ""
            ),
            reverse=True
        )

        return reports

    def get_history(self):

        scenarios = self.list_reports(
            "scenarios"
        )

        test_data = self.list_reports(
            "test-data"
        )

        test_cases = self.list_reports(
            "test-cases"
        )

        coverage = self.list_reports(
            "coverage"
        )

        return {
            "total_scenario_reports": len(scenarios),
            "total_test_data_reports": len(test_data),
            "total_test_case_reports": len(test_cases),
            "total_coverage_reports": len(coverage),

            "scenarios": scenarios,
            "test_data": test_data,
            "test_cases": test_cases,
            "coverage": coverage
        }
