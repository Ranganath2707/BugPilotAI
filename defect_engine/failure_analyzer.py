import json
from pathlib import Path
from datetime import datetime
from uuid import uuid4
from collections import Counter


class FailureAnalyzer:

    def load_report(self, file_path):

        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(
                f"Execution report not found: {path}"
            )

        with open(path, "r", encoding="utf-8") as file:
            report = json.load(file)

        if not isinstance(report.get("test_results"), list):
            raise ValueError("Invalid execution report")

        return report

    def classify_failure(self, result):

        error = str(result.get("error") or "").lower()
        action = str(result.get("failed_action") or "")
        status = result.get("status")

        if any(message in error for message in [
            "err_connection_refused",
            "err_name_not_resolved",
            "err_internet_disconnected",
            "err_connection_reset"
        ]):
            return {
                "category": "NETWORK_ERROR",
                "possible_cause": "Website or network unavailable",
                "recommended_action": "Check server and network connectivity"
            }

        if "strict mode violation" in error:
            return {
                "category": "LOCATOR_ERROR",
                "possible_cause": "Locator matches multiple elements",
                "recommended_action": "Inspect and correct the locator"
            }

        if status == "FAIL" and action.startswith("assert_"):
            return {
                "category": "ASSERTION_FAILURE",
                "possible_cause": "Observed behavior differs from expected behavior",
                "recommended_action": "Verify requirements and reproduce manually"
            }

        if "timeout" in error or "timed out" in error:
            return {
                "category": "TIMEOUT_ERROR",
                "possible_cause": "Element or page did not respond within the time limit",
                "recommended_action": "Check locator, page loading and application response"
            }

        if status == "FAIL":
            return {
                "category": "TEST_FAILURE",
                "possible_cause": "Test assertion or expected behavior failed",
                "recommended_action": "Review the test case and reproduce the failure"
            }

        return {
            "category": "EXECUTION_ERROR",
            "possible_cause": "Unexpected automation execution problem",
            "recommended_action": "Inspect execution logs and browser environment"
        }

    def analyze_failure(self, result):

        classification = self.classify_failure(result)

        screenshot = result.get("screenshot_path") or ""

        evidence_available = (
            bool(screenshot)
            and Path(screenshot).is_file()
        )

        return {
            "failure_id": "FAIL_" + uuid4().hex[:12].upper(),
            "test_case_id": result.get("test_case_id"),
            "scenario": result.get("scenario"),
            "test_type": result.get("type"),
            "test_priority": result.get("priority"),
            "execution_status": result.get("status"),
            "expected_result": result.get("expected_result"),
            "actual_result": result.get("actual_result"),
            "failed_step": result.get("failed_step"),
            "failed_action": result.get("failed_action"),
            "error_message": result.get("error"),
            "duration_seconds": result.get("duration_seconds"),
            "failure_category": classification["category"],
            "possible_cause": classification["possible_cause"],
            "recommended_action": classification["recommended_action"],
            "screenshot_path": screenshot,
            "evidence_available": evidence_available,
            "evidence_error": result.get("evidence_error"),
            "defect_status": "UNCONFIRMED",
            "requires_human_review": True
        }

    def analyze_report(self, report):

        results = report["test_results"]

        failures = []

        for result in results:

            if result.get("status") in ("FAIL", "ERROR"):

                failure = self.analyze_failure(result)

                failures.append(failure)

        categories = Counter(
            failure["failure_category"]
            for failure in failures
        )

        total = len(results)

        passed = sum(
            result.get("status") == "PASS"
            for result in results
        )

        failed = sum(
            result.get("status") == "FAIL"
            for result in results
        )

        errors = sum(
            result.get("status") == "ERROR"
            for result in results
        )

        return {
            "project_name": "BugPilot AI",
            "analysis_id": "FA_" + uuid4().hex.upper(),
            "analyzed_at": datetime.now().astimezone().isoformat(),
            "source_execution_date": report.get("execution_date"),
            "source_test_file": report.get("source_file"),
            "summary": {
                "total_test_cases": total,
                "passed": passed,
                "failed": failed,
                "errors": errors,
                "other_statuses": total - passed - failed - errors,
                "total_analyzed_failures": len(failures),
                "failure_percentage": round(
                    (failed + errors) / total * 100, 2
                ) if total else 0,
                "failures_with_evidence": sum(
                    failure["evidence_available"]
                    for failure in failures
                ),
                "confirmed_defects": 0,
                "requires_human_review": len(failures)
            },
            "failure_categories": dict(categories),
            "failures": failures
        }

    def save_report(self, report):

        output_dir = Path("failure_reports")

        output_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        output_path = (
            output_dir
            / f"{report['analysis_id']}_report.json"
        )

        with open(output_path, "w", encoding="utf-8") as file:

            json.dump(
                report,
                file,
                indent=4,
                ensure_ascii=False
            )

        return output_path