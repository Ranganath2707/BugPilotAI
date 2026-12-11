
import json
import csv

from pathlib import Path
from datetime import datetime


class ReportGenerator:

    def __init__(self, report_dir="reports"):

        self.report_dir = Path(report_dir)

        self.report_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        self.timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S_%f"
        )

    def generate_summary(self, results):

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
                    result["duration_seconds"]
                    for result in results
                ), 2
            )
        }

    def generate_json_report(
        self, results, source_file
    ):

        report_path = self.report_dir / (
            f"execution_report_{self.timestamp}.json"
        )

        report_data = {
            "project_name": "BugPilot AI",
            "execution_date": datetime.now().astimezone().isoformat(),
            "source_file": str(source_file),
            "summary": self.generate_summary(results),
            "test_results": results
        }

        with open(
            report_path, "w", encoding="utf-8"
        ) as file:

            json.dump(
                report_data,
                file,
                indent=4,
                ensure_ascii=False
            )

        return report_path

    def generate_csv_report(self, results):

        report_path = self.report_dir / (
            f"execution_report_{self.timestamp}.csv"
        )

        fieldnames = [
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
            report_path,
            "w",
            newline="",
            encoding="utf-8-sig"
        ) as file:

            writer = csv.DictWriter(
                file,
                fieldnames=fieldnames,
                extrasaction="ignore"
            )

            writer.writeheader()

            for result in results:

                safe_result = {}

                for key, value in result.items():

                    if isinstance(value, str) and (
                        value.lstrip().startswith(
                            ("=", "+", "-", "@")
                        )
                        or value.startswith(
                            ("\t", "\r", "\n")
                        )
                    ):
                        value = "'" + value

                    safe_result[key] = value

                writer.writerow(safe_result)

        return report_path

    def generate_all_reports(
        self, results, source_file
    ):

        json_path = self.generate_json_report(
            results, source_file
        )

        csv_path = self.generate_csv_report(
            results
        )

        print("\n" + "=" * 50)
        print("REPORT GENERATION COMPLETED")
        print("=" * 50)

        print("JSON Report:", json_path)
        print("CSV Report:", csv_path)

        return {
            "json_report": str(json_path),
            "csv_report": str(csv_path)
        }
