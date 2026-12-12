import json

from pathlib import Path
from datetime import datetime
from uuid import uuid4
from copy import deepcopy


class ReviewManager:

    def load_test_cases(self, file_path):

        with open(file_path, "r", encoding="utf-8") as file:

            data = json.load(file)

        if not data.get("test_cases"):

            raise ValueError("No test cases found")

        if not data.get("generation_id"):

            raise ValueError("Missing generation ID")

        return data

    def review_case(
        self,
        test_case,
        decision,
        reviewer,
        comments=""
    ):

        decision = decision.strip().upper()

        if decision not in (
            "APPROVED",
            "REJECTED",
            "PENDING"
        ):

            raise ValueError("Invalid review decision")

        if not reviewer.strip():

            raise ValueError("Reviewer name is required")

        reviewed_case = deepcopy(test_case)

        reviewed_case["approval_status"] = decision

        reviewed_case["reviewed_by"] = reviewer

        reviewed_case["review_comments"] = comments

        reviewed_case["reviewed_at"] = (
            datetime.now().astimezone().isoformat()
        )

        return reviewed_case

    def generate_summary(self, test_cases):

        approved = sum(
            case.get("approval_status") == "APPROVED"
            for case in test_cases
        )

        rejected = sum(
            case.get("approval_status") == "REJECTED"
            for case in test_cases
        )

        pending = sum(
            case.get("approval_status") == "PENDING"
            for case in test_cases
        )

        executable = sum(
            case.get("approval_status") == "APPROVED"
            and case.get("automation_supported") is True
            and bool(case.get("steps"))
            for case in test_cases
        )

        return {
            "total_test_cases": len(test_cases),
            "approved": approved,
            "rejected": rejected,
            "pending": pending,
            "eligible_for_automation": executable,
            "approved_manual_only": approved - executable
        }

    def create_review_report(
        self,
        original_data,
        reviewed_cases,
        reviewer
    ):

        summary = self.generate_summary(reviewed_cases)

        report = deepcopy(original_data)

        report["review_id"] = (
            "REV_" + uuid4().hex.upper()
        )

        report["reviewed_by"] = reviewer

        report["reviewed_at"] = (
            datetime.now().astimezone().isoformat()
        )

        report["review_status"] = (
            "COMPLETED"
            if summary["pending"] == 0
            else "PARTIAL"
        )

        report["test_cases"] = reviewed_cases

        report["review_summary"] = summary

        return report

    def save_review_report(self, report):

        output_dir = Path("reviewed_test_cases")

        output_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        output_path = output_dir / (
            f"{report['review_id']}_reviewed.json"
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

    def export_approved_cases(self, report):

        approved_cases = [

            deepcopy(case)

            for case in report["test_cases"]

            if (
                case.get("approval_status") == "APPROVED"
                and case.get("automation_supported") is True
                and bool(case.get("steps"))
            )
        ]

        if not approved_cases:

            return None

        execution_data = {

            "project_name": "BugPilot AI",

            "application_name":
                report["application_name"],

            "base_url":
                report["base_url"],

            "module":
                report["module"],

            "source": "AI_GENERATED",

            "source_generation_id":
                report["generation_id"],

            "source_review_id":
                report["review_id"],

            "reviewed_by":
                report["reviewed_by"],

            "exported_at":
                datetime.now().astimezone().isoformat(),

            "test_cases":
                approved_cases
        }

        output_dir = Path("approved_test_cases")

        output_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        output_path = output_dir / (
            f"{report['review_id']}_approved.json"
        )

        with open(
            output_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                execution_data,
                file,
                indent=4,
                ensure_ascii=False
            )

        return output_path