import json
import re

from pathlib import Path
from copy import deepcopy
from datetime import datetime
from uuid import uuid4

from database.repositories.approval_repository import (
    ApprovalRepository
)


class ReviewService:

    def __init__(self):

        self.generated_dir = Path("generated_test_cases")
        self.reviewed_dir = Path("reviewed_test_cases")
        self.approved_dir = Path("approved_test_cases")

        self.reviewed_dir.mkdir(parents=True, exist_ok=True)
        self.approved_dir.mkdir(parents=True, exist_ok=True)

        self.approval_repository = ApprovalRepository()

    def current_time(self):

        return datetime.now().astimezone().isoformat()

    def load_report(self, path):

        with open(path, "r", encoding="utf-8") as file:
            return json.load(file)

    def save_report(self, path, data):

        with open(path, "w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)

        return str(path)

    def get_test_cases(self, generation_id):

        if not re.fullmatch(
            r"TCGEN_[A-F0-9]{32}", generation_id
        ):
            raise ValueError("Invalid generation ID.")

        path = (
            self.generated_dir
            / f"{generation_id}_test_cases.json"
        )

        report = self.load_report(path)

        if report.get("generation_id") != generation_id:
            raise ValueError("Generation ID mismatch.")

        return report

    def submit_review(
        self,
        generation_id,
        reviewer,
        decisions,
        project_id=None
    ):

        original = self.get_test_cases(generation_id)

        report = deepcopy(original)

        test_cases = report["test_cases"]

        decision_map = {
            item["test_case_id"]: item
            for item in decisions
        }

        if len(decision_map) != len(decisions):
            raise ValueError(
                "Duplicate test case decisions."
            )

        known_ids = {
            case["test_case_id"]
            for case in test_cases
        }

        if not set(decision_map).issubset(known_ids):
            raise ValueError("Unknown test case ID.")

        # Require complete decisions for database reviews.
        if project_id is not None:

            if set(decision_map) != known_ids:
                raise ValueError(
                    "Database-backed reviews require "
                    "a decision for every test case."
                )

        reviewed_at = self.current_time()

        for case in test_cases:

            case_id = case["test_case_id"]

            case["approval_status"] = "PENDING"

            case.pop("reviewed_by", None)
            case.pop("review_comments", None)
            case.pop("reviewed_at", None)

            if case_id in decision_map:

                decision = decision_map[case_id]

                case["approval_status"] = decision["decision"]

                case["reviewed_by"] = reviewer

                case["review_comments"] = decision["comments"]

                case["reviewed_at"] = reviewed_at

        approved = sum(
            case["approval_status"] == "APPROVED"
            for case in test_cases
        )

        rejected = sum(
            case["approval_status"] == "REJECTED"
            for case in test_cases
        )

        pending = sum(
            case["approval_status"] == "PENDING"
            for case in test_cases
        )

        eligible = sum(
            case["approval_status"] == "APPROVED"
            and case.get("automation_supported") is True
            and bool(case.get("steps"))
            for case in test_cases
        )

        review_id = f"REV_{uuid4().hex.upper()}"

        report["review_id"] = review_id

        report["reviewed_by"] = reviewer

        report["reviewed_at"] = reviewed_at

        report["review_status"] = (
            "COMPLETED" if pending == 0 else "PARTIAL"
        )

        report["review_summary"] = {
            "total_test_cases": len(test_cases),
            "approved": approved,
            "rejected": rejected,
            "pending": pending,
            "eligible_for_automation": eligible,
            "approved_manual_only": sum(
                case["approval_status"] == "APPROVED"
                and case.get("automation_supported") is False
                for case in test_cases
            )
        }

        # PostgreSQL approval synchronization.
        database_result = {
            "status": "NOT_REQUESTED"
        }

        if project_id is not None:

            summary = (
                self.approval_repository.synchronize_review(
                    review_report=report,
                    project_id=project_id
                )
            )

            database_result = {
                "status": "SYNCHRONIZED",
                "project_id": project_id,
                **summary
            }

        report["database"] = database_result

        path = (
            self.reviewed_dir
            / f"{review_id}_reviewed.json"
        )

        output_path = self.save_report(path, report)

        return {
            **report,
            "report_file": output_path
        }

    def export_approved_cases(self, review_id):

        if not re.fullmatch(
            r"REV_[A-F0-9]{32}", review_id
        ):
            raise ValueError("Invalid review ID.")

        review_path = (
            self.reviewed_dir
            / f"{review_id}_reviewed.json"
        )

        report = self.load_report(review_path)

        if report.get("review_id") != review_id:
            raise ValueError("Review ID mismatch.")

        approved_cases = [
            case for case in report["test_cases"]
            if case.get("approval_status") == "APPROVED"
            and case.get("automation_supported") is True
            and case.get("steps")
        ]

        if not approved_cases:
            raise ValueError(
                "No approved automated test cases available."
            )

        result = {
            "project_name": "BugPilot AI",
            "application_name": report["application_name"],
            "base_url": report["base_url"],
            "module": report["module"],
            "source": "AI_GENERATED",
            "source_generation_id": report["generation_id"],
            "source_review_id": review_id,
            "reviewed_by": report["reviewed_by"],
            "exported_at": self.current_time(),
            "test_cases": approved_cases
        }

        from core.approval_gate import ApprovalGate

        ApprovalGate().validate(result)

        output_path = (
            self.approved_dir
            / f"{review_id}_approved.json"
        )

        self.save_report(output_path, result)

        return {
            "review_id": review_id,
            "total_approved_cases": len(approved_cases),
            "report_file": str(output_path)
        }