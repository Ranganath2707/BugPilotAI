import json
from pathlib import Path
from datetime import datetime
from collections import Counter
from uuid import uuid4

from openpyxl import Workbook

from export_engine.excel_styles import ExcelStyles


class RTMGenerator:

    def __init__(self):

        self.output_dir = Path("rtm_reports")

        self.output_dir.mkdir(
            parents=True,
            exist_ok=True
        )

    @staticmethod
    def load_json(file_path):

        path = Path(file_path)

        if not path.is_file():
            raise FileNotFoundError(
                f"File not found: {path}"
            )

        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)

    def load_test_cases(self, test_case_files):

        test_cases = {}

        for file_path in test_case_files:

            data = self.load_json(file_path)

            for case in data["test_cases"]:

                case_id = case["test_case_id"]

                if case_id in test_cases:

                    raise ValueError(
                        f"Duplicate test case: {case_id}"
                    )

                test_cases[case_id] = {
                    **case,
                    "source_file": str(file_path)
                }

        return test_cases

    def load_execution_results(
        self,
        execution_files,
        test_cases
    ):

        execution_results = {}

        for file_path in execution_files:

            report = self.load_json(file_path)

            for result in report["test_results"]:

                case_id = result["test_case_id"]

                if case_id not in test_cases:
                    continue

                expected_source = Path(
                    test_cases[case_id]["source_file"]
                ).resolve()

                actual_source = Path(
                    report["source_file"]
                ).resolve()

                if expected_source != actual_source:

                    raise ValueError(
                        f"Execution source mismatch: {case_id}"
                    )

                if case_id in execution_results:

                    raise ValueError(
                        f"Multiple execution results for "
                        f"{case_id}. Select one run."
                    )

                execution_results[case_id] = {
                    **result,
                    "execution_date": report.get(
                        "execution_date"
                    ),
                    "execution_report": str(file_path)
                }

        return execution_results

    @staticmethod
    def validate_mappings(
        requirements,
        mappings,
        test_cases
    ):

        requirement_ids = {
            item["requirement_id"]
            for item in requirements
        }

        if len(requirement_ids) != len(requirements):

            raise ValueError(
                "Duplicate requirement IDs"
            )

        seen = set()

        for mapping in mappings:

            requirement_id = mapping["requirement_id"]

            if requirement_id not in requirement_ids:

                raise ValueError(
                    f"Unknown requirement: {requirement_id}"
                )

            if requirement_id in seen:

                raise ValueError(
                    f"Duplicate mapping: {requirement_id}"
                )

            seen.add(requirement_id)

            case_ids = mapping["test_case_ids"]

            if len(case_ids) != len(set(case_ids)):

                raise ValueError(
                    f"Duplicate test mapping: {requirement_id}"
                )

            for case_id in case_ids:

                if case_id not in test_cases:

                    raise ValueError(
                        f"Unknown test case: {case_id}"
                    )

    @staticmethod
    def determine_status(case_ids, results):

        if not case_ids:
            return "UNCOVERED"

        statuses = [
            results.get(case_id, {}).get(
                "status",
                "NOT_EXECUTED"
            )
            for case_id in case_ids
        ]

        if "FAIL" in statuses:
            return "FAIL"

        if "ERROR" in statuses:
            return "ERROR"

        if all(status == "PASS" for status in statuses):
            return "PASS"

        if all(
            status == "NOT_EXECUTED"
            for status in statuses
        ):
            return "NOT_EXECUTED"

        return "PARTIALLY_EXECUTED"

    def generate(
        self,
        requirements_file,
        mapping_file,
        test_case_files,
        execution_files
    ):

        requirement_data = self.load_json(
            requirements_file
        )

        mapping_data = self.load_json(
            mapping_file
        )

        if (
            requirement_data["requirements_version"]
            != mapping_data["requirements_version"]
        ):

            raise ValueError(
                "Requirements version mismatch"
            )

        requirements = requirement_data["requirements"]

        mappings = mapping_data["mappings"]

        test_cases = self.load_test_cases(
            test_case_files
        )

        execution_results = self.load_execution_results(
            execution_files,
            test_cases
        )

        self.validate_mappings(
            requirements,
            mappings,
            test_cases
        )

        mapping_lookup = {
            item["requirement_id"]: item["test_case_ids"]
            for item in mappings
        }

        traceability_rows = []

        for requirement in requirements:

            requirement_id = requirement["requirement_id"]

            case_ids = mapping_lookup.get(
                requirement_id,
                []
            )

            linked_cases = []

            for case_id in case_ids:

                case = test_cases[case_id]

                result = execution_results.get(
                    case_id,
                    {}
                )

                linked_cases.append({
                    "test_case_id": case_id,
                    "scenario_id": case.get(
                        "scenario_id"
                    ),
                    "scenario": case.get("scenario"),
                    "expected_result": case.get(
                        "expected_result"
                    ),
                    "actual_result": result.get(
                        "actual_result"
                    ),
                    "execution_status": result.get(
                        "status",
                        "NOT_EXECUTED"
                    ),
                    "execution_date": result.get(
                        "execution_date"
                    ),
                    "execution_report": result.get(
                        "execution_report"
                    ),
                    "screenshot_path": result.get(
                        "screenshot_path"
                    )
                })

            status = self.determine_status(
                case_ids,
                execution_results
            )

            traceability_rows.append({
                **requirement,
                "mapped_test_cases": len(case_ids),
                "test_case_ids": case_ids,
                "requirement_status": status,
                "linked_test_cases": linked_cases
            })

        distribution = Counter(
            row["requirement_status"]
            for row in traceability_rows
        )

        total = len(requirements)

        uncovered = distribution["UNCOVERED"]

        covered = total - uncovered

        mapped_ids = {
            case_id
            for row in traceability_rows
            for case_id in row["test_case_ids"]
        }

        executed_ids = {
            case_id
            for case_id in mapped_ids
            if execution_results.get(
                case_id, {}
            ).get("status") in [
                "PASS", "FAIL", "ERROR"
            ]
        }

        summary = {
            "total_requirements": total,
            "covered_requirements": covered,
            "uncovered_requirements": uncovered,
            "requirement_coverage_percentage": round(
                covered / total * 100, 2
            ) if total else 0,
            "passed_requirements": distribution["PASS"],
            "failed_requirements": distribution["FAIL"],
            "error_requirements": distribution["ERROR"],
            "not_executed_requirements": distribution[
                "NOT_EXECUTED"
            ],
            "partially_executed_requirements": distribution[
                "PARTIALLY_EXECUTED"
            ],
            "total_mapped_test_cases": len(mapped_ids),
            "executed_mapped_test_cases": len(executed_ids),
            "test_execution_percentage": round(
                len(executed_ids) / len(mapped_ids) * 100, 2
            ) if mapped_ids else 0
        }

        return {
            "project_name": "BugPilot AI",
            "rtm_id": "RTM_" + uuid4().hex.upper(),
            "generated_at": datetime.now().astimezone().isoformat(),
            "application_name": requirement_data[
                "application_name"
            ],
            "requirements_version": requirement_data[
                "requirements_version"
            ],
            "source_requirements_file": str(
                requirements_file
            ),
            "source_mapping_file": str(mapping_file),
            "source_test_case_files": [
                str(path) for path in test_case_files
            ],
            "source_execution_files": [
                str(path) for path in execution_files
            ],
            "summary": summary,
            "traceability_matrix": traceability_rows
        }

    def export_json(self, report):

        output_path = self.output_dir / (
            report["rtm_id"] + "_report.json"
        )

        with open(
            output_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                report,
                file,
                indent=4,
                ensure_ascii=False
            )

        return output_path

    def export_excel(self, report):

        workbook = Workbook()

        summary_sheet = workbook.active

        summary_sheet.title = "RTM Summary"

        ExcelStyles.append_row(
            summary_sheet,
            ["Metric", "Value"]
        )

        for key, value in report["summary"].items():

            ExcelStyles.append_row(
                summary_sheet,
                [
                    key.replace("_", " ").title(),
                    value
                ]
            )

        ExcelStyles.format_worksheet(
            summary_sheet
        )

        matrix_sheet = workbook.create_sheet(
            "Traceability Matrix"
        )

        ExcelStyles.append_row(
            matrix_sheet,
            [
                "Requirement ID",
                "Requirement Title",
                "Description",
                "Priority",
                "Type",
                "Mapped Test Cases",
                "Test Case IDs",
                "Status",
                "Linked Defects",
                "Defect IDs"
            ]
        )

        for row in report["traceability_matrix"]:

            ExcelStyles.append_row(
                matrix_sheet,
                [
                    row["requirement_id"],
                    row["title"],
                    row["description"],
                    row["priority"],
                    row["type"],
                    row["mapped_test_cases"],
                    ", ".join(row["test_case_ids"]),
                    row["requirement_status"],
                    row.get("linked_defect_count", 0),
                    ", ".join(
                        row.get("linked_defect_ids", [])
                    )
                ]
            )

        ExcelStyles.format_worksheet(
            matrix_sheet
        )

        detail_sheet = workbook.create_sheet(
            "Test Case Mapping"
        )

        ExcelStyles.append_row(
            detail_sheet,
            [
                "Requirement ID",
                "Test Case ID",
                "Scenario ID",
                "Scenario",
                "Expected Result",
                "Actual Result",
                "Execution Status",
                "Execution Date",
                "Execution Report",
                "Screenshot"
            ]
        )

        for row in report["traceability_matrix"]:

            for case in row["linked_test_cases"]:

                ExcelStyles.append_row(
                    detail_sheet,
                    [
                        row["requirement_id"],
                        case["test_case_id"],
                        case["scenario_id"],
                        case["scenario"],
                        case["expected_result"],
                        case["actual_result"],
                        case["execution_status"],
                        case["execution_date"],
                        case["execution_report"],
                        case["screenshot_path"]
                    ]
                )

        ExcelStyles.format_worksheet(
            detail_sheet
        )

        gap_sheet = workbook.create_sheet(
            "Coverage Gaps"
        )

        ExcelStyles.append_row(
            gap_sheet,
            [
                "Requirement ID",
                "Requirement Title",
                "Description",
                "Priority",
                "Recommended Action"
            ]
        )

        for row in report["traceability_matrix"]:

            if row["requirement_status"] == "UNCOVERED":

                ExcelStyles.append_row(
                    gap_sheet,
                    [
                        row["requirement_id"],
                        row["title"],
                        row["description"],
                        row["priority"],
                        "Create and review test cases"
                    ]
                )

        ExcelStyles.format_worksheet(
            gap_sheet
        )

        output_path = self.output_dir / (
            report["rtm_id"] + "_report.xlsx"
        )

        workbook.save(output_path)

        workbook.close()

        return output_path