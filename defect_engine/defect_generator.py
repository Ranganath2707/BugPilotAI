import json

from pathlib import Path
from datetime import datetime
from uuid import uuid4
from typing import Literal
from collections import Counter

from pydantic import BaseModel, Field

from ai_engine.llm_client import GeminiClient

from defect_engine.defect_prompt_builder import (
    DefectPromptBuilder
)


class DefectDraft(BaseModel):

    title: str = Field(min_length=1)

    module: str = Field(min_length=1)

    description: str = Field(min_length=1)

    preconditions: list[str]

    steps_to_reproduce: list[str]

    severity: Literal[
        "Critical",
        "Major",
        "Minor",
        "Trivial",
        "Undetermined"
    ]

    priority: Literal[
        "High",
        "Medium",
        "Low",
        "Undetermined"
    ]

    possible_root_cause: str

    issue_type: Literal[
        "POTENTIAL_APPLICATION_DEFECT",
        "TEST_CASE_ISSUE",
        "AUTOMATION_ISSUE",
        "ENVIRONMENT_ISSUE",
        "NEEDS_INVESTIGATION"
    ]

    recommendation: str

    reasoning: str

    missing_information: list[str]


class DefectGenerator:

    def __init__(self):

        self.ai = GeminiClient()

        self.prompt_builder = DefectPromptBuilder()

    def load_failure_report(self, file_path):

        path = Path(file_path)

        if not path.is_file():

            raise FileNotFoundError(
                f"Failure report not found: {path}"
            )

        with open(path, "r", encoding="utf-8") as file:

            report = json.load(file)

        if not isinstance(report.get("failures"), list):

            raise ValueError("Invalid failure analysis report")

        if not report.get("analysis_id"):

            raise ValueError("Missing analysis ID")

        return report

    def generate_defect(self, failure, requirements=""):

        prompt = self.prompt_builder.build_prompt(
            failure=failure,
            requirements=requirements
        )

        response = self.ai.generate_response(
            prompt,
            json_mode=True
        )

        validated = DefectDraft.model_validate_json(
            response
        )

        draft = validated.model_dump()

        if draft["issue_type"] != "POTENTIAL_APPLICATION_DEFECT":

            draft["severity"] = "Undetermined"

        return {
            "defect_id": "DEF_" + uuid4().hex[:12].upper(),

            "source_failure_id": failure["failure_id"],

            "test_case_id": failure["test_case_id"],

            "generated_at": datetime.now().astimezone().isoformat(),

            **draft,

            "expected_result": failure.get("expected_result"),

            "actual_result": failure.get("actual_result"),

            "execution_status": failure.get("execution_status"),

            "failure_category": failure.get("failure_category"),

            "failed_step": failure.get("failed_step"),

            "failed_action": failure.get("failed_action"),

            "error_message": failure.get("error_message"),

            "screenshot_path": failure.get("screenshot_path"),

            "evidence_available": failure.get(
                "evidence_available", False
            ),

            "defect_status": "UNCONFIRMED",

            "review_status": "PENDING",

            "requires_human_review": True,

            "reviewed_by": None,

            "review_comments": None
        }

    def generate_summary(self, defects):

        issue_types = Counter(
            defect["issue_type"]
            for defect in defects
        )

        severity_distribution = Counter(
            defect["severity"]
            for defect in defects
        )

        priority_distribution = Counter(
            defect["priority"]
            for defect in defects
        )

        return {
            "total_generated_drafts": len(defects),

            "potential_application_defects": issue_types.get(
                "POTENTIAL_APPLICATION_DEFECT", 0
            ),

            "test_case_issues": issue_types.get(
                "TEST_CASE_ISSUE", 0
            ),

            "automation_issues": issue_types.get(
                "AUTOMATION_ISSUE", 0
            ),

            "environment_issues": issue_types.get(
                "ENVIRONMENT_ISSUE", 0
            ),

            "needs_investigation": issue_types.get(
                "NEEDS_INVESTIGATION", 0
            ),

            "confirmed_defects": 0,

            "pending_human_review": len(defects),

            "severity_distribution": dict(
                severity_distribution
            ),

            "priority_distribution": dict(
                priority_distribution
            )
        }

    def generate_report(
        self,
        failure_report,
        requirements="",
        max_failures=10
    ):

        if not 1 <= max_failures <= 30:

            raise ValueError(
                "Maximum failures must be between 1 and 30"
            )

        failures = failure_report["failures"]

        defects = []

        generation_errors = []

        selected_failures = failures[:max_failures]

        for index, failure in enumerate(
            selected_failures,
            start=1
        ):

            print(
                f"Analyzing failure {index} "
                f"of {len(selected_failures)}..."
            )

            try:

                defect = self.generate_defect(
                    failure=failure,
                    requirements=requirements
                )

                defects.append(defect)

                print(
                    "Draft generated:",
                    defect["defect_id"]
                )

            except Exception as error:

                generation_errors.append({
                    "failure_id": failure.get("failure_id"),
                    "test_case_id": failure.get("test_case_id"),
                    "error": str(error)
                })

                print(
                    "Draft generation failed:",
                    failure.get("test_case_id")
                )

        if generation_errors and not defects:
            status = "FAILED"

        elif generation_errors:
            status = "PARTIAL"

        else:
            status = "SUCCESS"

        return {
            "project_name": "BugPilot AI",

            "generation_id": "DEFGEN_" + uuid4().hex.upper(),

            "generated_at": datetime.now().astimezone().isoformat(),

            "source_analysis_id": failure_report["analysis_id"],

            "source_execution_report": failure_report.get(
                "source_execution_report"
            ),

            "ai_model": self.ai.model,

            "generation_status": status,

            "review_status": "PENDING" if defects else "NOT_REQUIRED",

            "total_source_failures": len(failures),

            "processed_failures": len(selected_failures),

            "unprocessed_failures": (
                len(failures) - len(selected_failures)
            ),

            "summary": self.generate_summary(defects),

            "defects": defects,

            "generation_errors": generation_errors
        }

    def save_report(self, report):

        output_dir = Path("generated_defects")

        output_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        output_path = (
            output_dir /
            f"{report['generation_id']}_defects.json"
        )

        with open(output_path, "w", encoding="utf-8") as file:

            json.dump(
                report,
                file,
                indent=4,
                ensure_ascii=False
            )

        return output_path