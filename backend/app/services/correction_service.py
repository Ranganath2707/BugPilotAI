import json
import re

from copy import deepcopy
from pathlib import Path
from datetime import datetime
from uuid import uuid4

from core.engine import TestExecutionEngine
from backend.app.services.review_service import ReviewService
from backend.app.services.ai_service import AIService


class CorrectionService:

    def __init__(self):

        self.review_service = ReviewService()
        self.output_dir = Path("generated_test_cases")
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def validate_steps(self, steps, allowed_locators, base_url):

        supported_actions = TestExecutionEngine.SUPPORTED_ACTIONS

        if not steps:
            raise ValueError("Automation steps are required.")

        if steps[0].get("action") != "navigate":
            raise ValueError("First step must be navigate.")

        assertion_count = 0

        for index, step in enumerate(steps, start=1):

            action = step.get("action")

            if action not in supported_actions:
                raise ValueError(
                    f"Unsupported action at step {index}."
                )

            required_fields = supported_actions[action]

            expected_fields = {"action", *required_fields}

            if set(step.keys()) != expected_fields:
                raise ValueError(
                    f"Invalid fields at step {index}."
                )

            for field in required_fields:

                if not isinstance(step.get(field), str):
                    raise ValueError(
                        f"Invalid field at step {index}."
                    )

            if action == "navigate":

                if step["url"] != base_url:
                    raise ValueError(
                        "Navigation URL is not allowed."
                    )

            if "selector" in step:

                if step["selector"] not in allowed_locators:
                    raise ValueError(
                        f"Unknown locator at step {index}."
                    )

            if action.startswith("assert_"):
                assertion_count += 1

        if assertion_count == 0:
            raise ValueError(
                "At least one assertion is required."
            )

    def correct_test_cases(
        self,
        generation_id,
        corrected_by,
        corrections,
        project_id=None
    ):

        corrected_by = corrected_by.strip()

        if not corrected_by:
            raise ValueError("Corrector name is required.")

        original = self.review_service.get_test_cases(
            generation_id
        )

        report = deepcopy(original)

        base_url = report["base_url"]

        if base_url != "http://127.0.0.1:8000/registration.html":
            raise ValueError(
                "Only the registration demo is currently supported."
            )

        context = AIService().preprocess_scan(
            report["source_scan_id"]
        )["data"]

        if context["website_url"] != base_url:
            raise ValueError("Source URL mismatch.")

        allowed_locators = {
            element["locator"]
            for element in context["elements"]
            if element.get("locator")
        }

        # Known success-message locator in our demo.
        allowed_locators.add("#message")

        correction_ids = [
            item["test_case_id"]
            for item in corrections
        ]

        if len(correction_ids) != len(set(correction_ids)):
            raise ValueError("Duplicate corrections.")

        correction_map = {
            item["test_case_id"]: item
            for item in corrections
        }

        known_ids = {
            case["test_case_id"]
            for case in report["test_cases"]
        }

        if not set(correction_map).issubset(known_ids):
            raise ValueError("Unknown test case ID.")

        corrected_at = datetime.now().astimezone().isoformat()

        correction_history = []

        for case in report["test_cases"]:

            case_id = case["test_case_id"]

            if case_id in correction_map:

                correction = correction_map[case_id]

                self.validate_steps(
                    correction["steps"],
                    allowed_locators,
                    base_url
                )

                if not correction["correction_reason"].strip():
                    raise ValueError(
                        "Correction reason is required."
                    )

                correction_history.append({
                    "test_case_id": case_id,
                    "corrected_by": corrected_by,
                    "corrected_at": corrected_at,
                    "reason": correction["correction_reason"],
                    "previous_steps": deepcopy(case["steps"]),
                    "previous_expected_result": case["expected_result"]
                })

                case["steps"] = correction["steps"]
                case["manual_steps"] = correction["manual_steps"]
                case["test_data"] = correction["test_data"]
                case["expected_result"] = correction["expected_result"]

                case["automation_supported"] = True
                case["requires_review"] = True
                case["corrected_by"] = corrected_by
                case["corrected_at"] = corrected_at
                case["correction_reason"] = correction["correction_reason"]

            # Every case requires fresh approval.
            case["approval_status"] = "PENDING"

            case.pop("reviewed_by", None)
            case.pop("reviewed_at", None)
            case.pop("review_comments", None)

        new_generation_id = f"TCGEN_{uuid4().hex.upper()}"

        report["generation_id"] = new_generation_id
        report["parent_generation_id"] = generation_id
        report["generation_type"] = "HUMAN_CORRECTED"
        report["generated_at"] = corrected_at
        report["corrected_by"] = corrected_by
        report["review_status"] = "PENDING"
        report["correction_history"] = correction_history

        report.pop("review_id", None)
        report.pop("reviewed_by", None)
        report.pop("reviewed_at", None)
        report.pop("review_summary", None)
        report.pop("summary", None)

        report["correction_summary"] = {
            "total_test_cases": len(report["test_cases"]),
            "corrected_cases": len(correction_history),
            "unchanged_cases": (
                len(report["test_cases"])
                - len(correction_history)
            ),
            "pending_approval": len(report["test_cases"])
        }

        database_result = {
            "status": "NOT_REQUESTED"
        }

        if project_id is not None:

            from database.repositories.test_case_repository import (
                TestCaseRepository
            )

            repository = TestCaseRepository()

            original_records = repository.get_test_cases(
                project_id=project_id,
                generation_id=generation_id,
                page_size=100
            )

            expected_ids = {
                case["test_case_id"]
                for case in original["test_cases"]
            }

            actual_ids = {
                case["test_case_id"]
                for case in original_records["items"]
            }

            if (
                expected_ids != actual_ids
                or original_records["total"] != len(expected_ids)
            ):
                raise ValueError(
                    "Original generation does not belong "
                    "to the selected project."
                )

            ai_service = AIService()

            scan_report = ai_service.scanner_service.get_report(
                report["source_scan_id"]
            )

            scenario_generation_id = report[
                "source_scenario_generation_id"
            ]

            if not re.fullmatch(
                r"GEN_[A-F0-9]{32}",
                scenario_generation_id
            ):
                raise ValueError(
                    "Invalid scenario generation ID."
                )

            scenario_path = (
                Path("generated_scenarios")
                / f"{scenario_generation_id}_scenarios.json"
            )

            with open(
                scenario_path,
                "r",
                encoding="utf-8"
            ) as file:

                scenario_report = json.load(file)

            report["project_id"] = project_id

            database_result = ai_service.repository.save_test_cases(
                project_id=project_id,
                scan_report=scan_report,
                scenario_report=scenario_report,
                case_report=report
            )

        report["database"] = database_result

        output_path = (
            self.output_dir
            / f"{new_generation_id}_test_cases.json"
        )

        with open(output_path, "w", encoding="utf-8") as file:

            json.dump(
                report,
                file,
                indent=4,
                ensure_ascii=False
            )

        return {
            **report,
            "report_file": str(output_path)
        }
