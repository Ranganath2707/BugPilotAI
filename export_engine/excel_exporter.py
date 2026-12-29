from export_engine.project_scope import resolve_execution_project

import json

from pathlib import Path
from datetime import datetime

from openpyxl import Workbook
from openpyxl.chart import PieChart, BarChart, Reference
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.formatting.rule import CellIsRule

from export_engine.excel_styles import ExcelStyles
from database.repositories.defect_adapter import DefectAdapter as DefectRepository


class ExcelExporter:

    def __init__(self):

        self.output_dir = Path("excel_reports")

        self.output_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        self.repository = DefectRepository()

    @staticmethod
    def load_json(file_path):

        path = Path(file_path)

        if not path.is_file():
            raise FileNotFoundError(
                f"Report not found: {path}"
            )

        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)

    @staticmethod
    def format_list(values):

        return "\n".join(
            f"{index}. {value}"
            for index, value in enumerate(values or [], 1)
        )

    @staticmethod
    def format_json(value):

        return json.dumps(
            value,
            indent=2,
            ensure_ascii=False
        )

    def create_dashboard(self, workbook, execution, defects):

        ws = workbook.active
        ws.title = "Dashboard"

        ws.merge_cells("A1:F2")

        ws["A1"] = "BUGPILOT AI - TESTING DASHBOARD"

        ws["A1"].font = Font(
            size=20,
            bold=True,
            color="FFFFFF"
        )

        ws["A1"].fill = PatternFill(
            "solid",
            fgColor="17365D"
        )

        ws["A1"].alignment = Alignment(
            horizontal="center",
            vertical="center"
        )

        ws["A4"] = "Generated At"
        ws["B4"] = datetime.now().strftime(
            "%d-%m-%Y %H:%M:%S"
        )

        ws["A5"] = "Execution Date"
        ws["B5"] = ExcelStyles.safe_value(
            execution.get("execution_date", "")
        )

        ws["A6"] = "Execution Source"
        ws["B6"] = ExcelStyles.safe_value(
            execution.get("source_file", "")
        )

        results = execution["test_results"]

        passed = sum(
            item.get("status") == "PASS"
            for item in results
        )

        failed = sum(
            item.get("status") == "FAIL"
            for item in results
        )

        errors = sum(
            item.get("status") == "ERROR"
            for item in results
        )

        other = len(results) - passed - failed - errors

        rows = [
            ["Metric", "Value"],
            ["Total Test Cases", len(results)],
            ["Passed", passed],
            ["Failed", failed],
            ["Errors", errors],
            ["Other Statuses", other],
            ["Pass Percentage", None],
            ["Total Issue Drafts", len(defects)],
            ["Rejected Drafts", sum(
                d["status"] == "REJECTED"
                for d in defects
            )],
            ["Pending Review", sum(
                d["status"] == "PENDING_REVIEW"
                for d in defects
            )],
            ["Confirmed Defects", sum(
                d["status"] not in [
                    "REJECTED", "PENDING_REVIEW"
                ]
                for d in defects
            )]
        ]

        for index, row in enumerate(rows, start=8):

            for column, value in enumerate(row, start=1):

                ws.cell(
                    row=index,
                    column=column,
                    value=value
                )

        ws["B14"] = "=IFERROR(B10/B9,0)"
        ws["B14"].number_format = "0.00%"

        ExcelStyles.style_header(ws, row=8)

        ws["A20"] = (
            "Defect statistics include all database records."
        )

        ws["A21"] = (
            "Execution statistics refer to the selected report."
        )

        ws.column_dimensions["A"].width = 35
        ws.column_dimensions["B"].width = 45

        ws.sheet_view.showGridLines = False

        if results:

            pie = PieChart()

            pie.title = "Execution Status Distribution"

            labels = Reference(
                ws,
                min_col=1,
                min_row=10,
                max_row=13
            )

            data = Reference(
                ws,
                min_col=2,
                min_row=10,
                max_row=13
            )

            pie.add_data(data)
            pie.set_categories(labels)

            pie.width = 15
            pie.height = 9

            ws.add_chart(pie, "D8")

            bar = BarChart()

            bar.title = "Test Execution Summary"
            bar.y_axis.title = "Test Cases"

            bar.add_data(data)
            bar.set_categories(labels)

            bar.width = 15
            bar.height = 9

            ws.add_chart(bar, "D26")

    def create_scenarios_sheet(self, workbook, report):

        ws = workbook.create_sheet("Test Scenarios")

        ExcelStyles.append_row(ws, [
            "Scenario ID",
            "Title",
            "Description",
            "Type",
            "Technique",
            "Priority",
            "Related Elements",
            "Expected Behavior",
            "Requires Review",
            "Approval Status"
        ])

        for scenario in report.get("test_scenarios", []):

            ExcelStyles.append_row(ws, [
                scenario.get("scenario_id"),
                scenario.get("title"),
                scenario.get("description"),
                scenario.get("type"),
                scenario.get("technique"),
                scenario.get("priority"),
                ", ".join(
                    scenario.get("related_elements", [])
                ),
                scenario.get("expected_behavior"),
                scenario.get("requires_review"),
                scenario.get("approval_status")
            ])

        ExcelStyles.format_worksheet(
            ws,
            status_columns=[10],
            priority_columns=[6]
        )

    def create_test_cases_sheet(self, workbook, report):

        ws = workbook.create_sheet("Test Cases")

        ExcelStyles.append_row(ws, [
            "Test Case ID",
            "Scenario ID",
            "Scenario",
            "Type",
            "Priority",
            "Technique",
            "Preconditions",
            "Test Data",
            "Manual Steps",
            "Automation Steps",
            "Expected Result",
            "Automation Supported",
            "Approval Status"
        ])

        for case in report.get("test_cases", []):

            ExcelStyles.append_row(ws, [
                case.get("test_case_id"),
                case.get("scenario_id"),
                case.get("scenario"),
                case.get("type"),
                case.get("priority"),
                case.get("technique"),
                self.format_list(
                    case.get("preconditions")
                ),
                self.format_json(
                    case.get("test_data", {})
                ),
                self.format_list(
                    case.get("manual_steps")
                ),
                self.format_json(
                    case.get("steps", [])
                ),
                case.get("expected_result"),
                case.get("automation_supported"),
                case.get("approval_status")
            ])

        ExcelStyles.format_worksheet(
            ws,
            status_columns=[13],
            priority_columns=[5]
        )

    def create_execution_sheet(self, workbook, report):

        ws = workbook.create_sheet("Execution Results")

        ExcelStyles.append_row(ws, [
            "Test Case ID",
            "Scenario",
            "Type",
            "Priority",
            "Expected Result",
            "Actual Result",
            "Status",
            "Duration (Seconds)",
            "Failed Step",
            "Failed Action",
            "Error Message",
            "Screenshot Path",
            "Evidence Error"
        ])

        for result in report["test_results"]:

            ExcelStyles.append_row(ws, [
                result.get("test_case_id"),
                result.get("scenario"),
                result.get("type"),
                result.get("priority"),
                result.get("expected_result"),
                result.get("actual_result"),
                result.get("status"),
                result.get("duration_seconds"),
                result.get("failed_step"),
                result.get("failed_action"),
                result.get("error"),
                result.get("screenshot_path"),
                result.get("evidence_error")
            ])

        ExcelStyles.format_worksheet(
            ws,
            priority_columns=[4]
        )

        if ws.max_row >= 2:

            colors = {
                "PASS": "C6EFCE",
                "FAIL": "FFC7CE",
                "ERROR": "FFEB9C"
            }

            for status, color in colors.items():

                ws.conditional_formatting.add(
                    f"G2:G{ws.max_row}",
                    CellIsRule(
                        operator="equal",
                        formula=[f'"{status}"'],
                        fill=PatternFill(
                            "solid",
                            fgColor=color
                        )
                    )
                )

    def create_defects_sheet(self, workbook, defects):

        ws = workbook.create_sheet("Defect Report")

        ExcelStyles.append_row(ws, [
            "Defect ID",
            "Test Case ID",
            "Title",
            "Module",
            "Description",
            "Issue Type",
            "Severity",
            "Priority",
            "Status",
            "Assigned To",
            "Expected Result",
            "Actual Result",
            "Possible Root Cause",
            "Recommendation",
            "Reviewed By",
            "Review Comments",
            "Created At",
            "Updated At"
        ])

        for defect in defects:

            ExcelStyles.append_row(ws, [
                defect.get("defect_id"),
                defect.get("test_case_id"),
                defect.get("title"),
                defect.get("module"),
                defect.get("description"),
                defect.get("issue_type"),
                defect.get("severity"),
                defect.get("priority"),
                defect.get("status"),
                defect.get("assigned_to"),
                defect.get("expected_result"),
                defect.get("actual_result"),
                defect.get("possible_root_cause"),
                defect.get("recommendation"),
                defect.get("reviewed_by"),
                defect.get("review_comments"),
                defect.get("created_at"),
                defect.get("updated_at")
            ])

        ExcelStyles.format_worksheet(
            ws,
            status_columns=[9],
            priority_columns=[8]
        )

    def create_evidence_sheet(self, workbook, defects):

        ws = workbook.create_sheet("Evidence")

        ExcelStyles.append_row(ws, [
            "Evidence ID",
            "Defect ID",
            "Test Case ID",
            "Screenshot Path",
            "Original Path",
            "Format",
            "Size (Bytes)",
            "Width",
            "Height",
            "SHA256",
            "Evidence Status",
            "Integrity Verified At Import",
            "File Currently Exists"
        ])

        for defect in defects:

            evidence_records = self.repository.get_evidence(
                defect["defect_id"]
            )

            for evidence in evidence_records:

                file_path = evidence.get("file_path")

                exists = bool(
                    file_path and Path(file_path).is_file()
                )

                ExcelStyles.append_row(ws, [
                    evidence.get("evidence_id"),
                    defect.get("defect_id"),
                    defect.get("test_case_id"),
                    file_path,
                    evidence.get("original_path"),
                    evidence.get("file_format"),
                    evidence.get("file_size_bytes"),
                    evidence.get("width"),
                    evidence.get("height"),
                    evidence.get("sha256"),
                    evidence.get("evidence_status"),
                    bool(
                        evidence.get("integrity_verified")
                    ),
                    exists
                ])

        ExcelStyles.format_worksheet(
            ws,
            status_columns=[11]
        )

    def export(
        self,
        scenario_file,
        test_case_file,
        execution_file
    ):

        scenarios = self.load_json(scenario_file)
        test_cases = self.load_json(test_case_file)
        execution = self.load_json(execution_file)

        if not isinstance(scenarios.get("test_scenarios"), list):
            raise ValueError("Invalid scenario report")

        if not isinstance(test_cases.get("test_cases"), list):
            raise ValueError("Invalid test case report")

        if not isinstance(execution.get("test_results"), list):
            raise ValueError("Invalid execution report")

        if (
            test_cases.get("source_scenario_generation_id")
            != scenarios.get("generation_id")
        ):
            raise ValueError(
                "Scenario and test case reports do not match"
            )

        project_id = resolve_execution_project(execution)

        if type(project_id) is int and project_id > 0:
            defects = self.repository.list_defects(
                project_id=project_id
            )
        else:
            # Never include unrelated project defects.
            defects = []

        workbook = Workbook()

        self.create_dashboard(
            workbook, execution, defects
        )

        self.create_scenarios_sheet(
            workbook, scenarios
        )

        self.create_test_cases_sheet(
            workbook, test_cases
        )

        self.create_execution_sheet(
            workbook, execution
        )

        self.create_defects_sheet(
            workbook, defects
        )

        self.create_evidence_sheet(
            workbook, defects
        )

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S_%f"
        )

        output_path = self.output_dir / (
            f"BugPilot_AI_Report_{timestamp}.xlsx"
        )

        workbook.save(output_path)

        workbook.close()

        return output_path

