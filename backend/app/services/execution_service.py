import csv
import json
import re
import threading
import uuid

from datetime import datetime
from pathlib import Path

from core.engine import TestExecutionEngine
from core.approval_gate import ApprovalGate
from database.repositories.execution_repository import (
    ExecutionRepository
)


execution_lock = threading.Lock()


class ExecutionService:

    def __init__(self):

        self.approved_dir = Path("approved_test_cases")
        self.report_dir = Path("reports")
        self.execution_repository = ExecutionRepository()

        self.report_dir.mkdir(
            parents=True,
            exist_ok=True
        )

    @staticmethod
    def load_json(file_path):

        if not file_path.is_file():
            raise FileNotFoundError("Report not found.")

        with open(file_path, "r", encoding="utf-8") as file:
            return json.load(file)

    def get_approved_report(self, review_id):

        if not re.fullmatch(
            r"REV_[A-F0-9]{32}", review_id
        ):
            raise ValueError("Invalid review ID.")

        file_path = (
            self.approved_dir /
            f"{review_id}_approved.json"
        )

        report = self.load_json(file_path)

        if report.get("source_review_id") != review_id:
            raise ValueError("Review ID mismatch.")

        review_path = (
            Path("reviewed_test_cases") /
            f"{review_id}_reviewed.json"
        )

        review = self.load_json(review_path)

        if review.get("review_id") != review_id:
            raise ValueError("Invalid review report.")

        if (
            report.get("source_generation_id")
            != review.get("generation_id")
        ):
            raise ValueError("Generation ID mismatch.")

        approved_cases = [
            case
            for case in review.get("test_cases", [])
            if case.get("approval_status") == "APPROVED"
            and case.get("automation_supported") is True
            and case.get("steps")
        ]

        if report.get("test_cases") != approved_cases:
            raise PermissionError(
                "Approved test cases do not match review."
            )

        ApprovalGate().validate(report)

        return file_path, report

    @staticmethod
    def generate_summary(results):

        total = len(results)

        passed = sum(
            result["status"] == "PASS"
            for result in results
        )

        failed = sum(
            result["status"] == "FAIL"
            for result in results
        )

        errors = sum(
            result["status"] == "ERROR"
            for result in results
        )

        return {
            "total_test_cases": total,
            "passed": passed,
            "failed": failed,
            "errors": errors,
            "pass_percentage": round(
                passed / total * 100, 2
            ) if total else 0,
            "total_duration_seconds": round(
                sum(
                    result.get("duration_seconds", 0)
                    for result in results
                ),
                2
            )
        }

    @staticmethod
    def safe_csv_value(value):

        if isinstance(value, str):

            if value.lstrip().startswith(
                ("=", "+", "-", "@")
            ) or value.startswith(("\t", "\r", "\n")):
                return "'" + value

        return value

    def save_reports(self, report):

        execution_id = report["execution_id"]

        json_path = (
            self.report_dir /
            f"execution_report_{execution_id}.json"
        )

        csv_path = (
            self.report_dir /
            f"execution_report_{execution_id}.csv"
        )

        fields = [
            "test_case_id",
            "scenario",
            "type",
            "priority",
            "expected_result",
            "actual_result",
            "status",
            "duration_seconds",
            "failed_step",
            "failed_action",
            "screenshot_path",
            "evidence_error",
            "error"
        ]

        with open(
            csv_path,
            "w",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=fields
            )

            writer.writeheader()

            for result in report["test_results"]:

                row = {
                    field: self.safe_csv_value(
                        result.get(field, "")
                    )
                    for field in fields
                }

                writer.writerow(row)

        report["json_report"] = str(json_path)
        report["csv_report"] = str(csv_path)

        with open(
            json_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                report,
                file,
                indent=4,
                ensure_ascii=False
            )

        return report

    def execute_tests(
        self,
        review_id,
        headless=True,
        project_id=None
    ):

        if not execution_lock.acquire(blocking=False):
            raise RuntimeError(
                "Another execution is already running."
            )

        try:

            file_path, approved_report = (
                self.get_approved_report(review_id)
            )

            # Validate current PostgreSQL approval.
            if project_id is not None:

                self.execution_repository.validate_approved_execution(
                    project_id=project_id,
                    approved_report=approved_report
                )

            execution_id = (
                "EXEC_" + uuid.uuid4().hex.upper()
            )

            engine = TestExecutionEngine(
                headless=headless
            )

            results = engine.run(str(file_path))

            summary = self.generate_summary(results)

            report = {
                "project_name": "BugPilot AI",
                "project_id": project_id,
                "execution_id": execution_id,
                "execution_date": (
                    datetime.now().astimezone().isoformat()
                ),
                "source_file": str(file_path),
                "source_review_id": review_id,
                "source_generation_id": (
                    approved_report.get(
                        "source_generation_id"
                    )
                ),
                "application_name": (
                    approved_report.get("application_name")
                ),
                "module": approved_report.get("module"),
                "execution_status": "COMPLETED",
                "summary": summary,
                "test_results": results
            }

            # Preserve execution reports before DB insertion.
            report = self.save_reports(report)

            database_result = {
                "status": "NOT_REQUESTED"
            }

            if project_id is not None:

                database_result = (
                    self.execution_repository.import_execution(
                        project_id=project_id,
                        report=report
                    )
                )

            report["database"] = database_result

            # Update JSON with database storage status.
            with open(
                report["json_report"],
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
                "success": True,
                "message": "Test execution completed.",
                "data": report
            }

        finally:
            execution_lock.release()

    def list_reports(self):

        reports = []

        files = sorted(
            self.report_dir.glob(
                "execution_report_EXEC_*.json"
            ),
            key=lambda path: path.stat().st_mtime,
            reverse=True
        )

        for file_path in files:

            report = self.load_json(file_path)

            reports.append({
                "execution_id": report.get("execution_id"),
                "execution_date": report.get("execution_date"),
                "application_name": report.get("application_name"),
                "module": report.get("module"),
                "summary": report.get("summary"),
                "report_file": str(file_path)
            })

        return {
            "success": True,
            "message": "Execution reports retrieved.",
            "data": {
                "total_reports": len(reports),
                "reports": reports
            }
        }

    def get_report(self, execution_id):

        if not re.fullmatch(
            r"EXEC_[A-F0-9]{32}", execution_id
        ):
            raise ValueError("Invalid execution ID.")

        file_path = (
            self.report_dir /
            f"execution_report_{execution_id}.json"
        )

        report = self.load_json(file_path)

        if report.get("execution_id") != execution_id:
            raise ValueError("Execution ID mismatch.")

        return {
            "success": True,
            "message": "Execution report retrieved.",
            "data": report
        }
    def import_cli_report(self, report_filename):

        if not re.fullmatch(
            r"execution_report_\d{8}_\d{6}_\d{6}\.json",
            report_filename
        ):
            raise ValueError("Invalid report filename.")

        report_path = (
            self.report_dir / report_filename
        ).resolve()

        if report_path.parent != self.report_dir.resolve():
            raise PermissionError("Invalid report location.")

        original_report = self.load_json(report_path)

        results = original_report.get("test_results")

        if not isinstance(results, list) or not results:
            raise ValueError("Invalid execution results.")

        for result in results:

            if not isinstance(result, dict):
                raise ValueError("Invalid test result.")

            if not result.get("test_case_id"):
                raise ValueError("Missing test case ID.")

            if result.get("status") not in {
                "PASS", "FAIL", "ERROR"
            }:
                raise ValueError("Invalid execution status.")

        execution_id = (
            "EXEC_" + uuid.uuid4().hex.upper()
        )

        report = {
            **original_report,
            "execution_id": execution_id,
            "execution_source": "CLI_IMPORT",
            "imported_at": datetime.now().astimezone().isoformat(),
            "source_cli_report": str(report_path),
            "execution_status": "COMPLETED",
            "summary": self.generate_summary(results),
            "test_results": results
        }

        report = self.save_reports(report)

        return {
            "success": True,
            "message": "CLI execution report imported successfully.",
            "data": report
        }