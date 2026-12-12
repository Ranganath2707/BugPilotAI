import json

from pathlib import Path
from datetime import datetime
from uuid import uuid4
from typing import Literal

from pydantic import BaseModel, Field

from ai_engine.llm_client import GeminiClient
from ai_engine.prompt_builder import PromptBuilder
from core.engine import TestExecutionEngine


class GeneratedTestCase(BaseModel):

    test_case_id: str = Field(min_length=1)
    scenario_id: str = Field(min_length=1)
    scenario: str = Field(min_length=1)

    type: Literal["Positive", "Negative"]
    priority: Literal["High", "Medium", "Low"]

    technique: str
    preconditions: list[str]
    test_data: dict[str, str]

    manual_steps: list[str] = Field(min_length=1)
    steps: list[dict[str, str]]

    expected_result: str = Field(min_length=1)

    automation_supported: bool
    requires_review: bool


class TestCaseResponse(BaseModel):

    test_cases: list[GeneratedTestCase] = Field(
        min_length=1
    )


class TestCaseGenerator:

    def __init__(self):

        self.ai = GeminiClient()

        self.prompt_builder = PromptBuilder()

        self.supported_actions = (
            TestExecutionEngine.SUPPORTED_ACTIONS
        )

    def load_json(self, file_path):

        with open(
            file_path,
            "r",
            encoding="utf-8"
        ) as file:

            return json.load(file)

    def validate_test_cases(
        self,
        response,
        context,
        scenario_data,
        max_cases,
        extra_locators=None
    ):

        validated = (
            TestCaseResponse.model_validate_json(
                response
            )
        )

        test_cases = validated.model_dump()[
            "test_cases"
        ]

        if len(test_cases) > max_cases:

            raise ValueError(
                "AI generated too many test cases"
            )

        scenario_ids = {
            scenario["scenario_id"]
            for scenario in
            scenario_data["test_scenarios"]
        }

        allowed_locators = {
            element["locator"]
            for element in context["elements"]
            if element.get("locator_valid")
            and element.get("locator")
        }

        allowed_locators.update(
            extra_locators or []
        )

        seen_ids = set()

        for test_case in test_cases:

            test_id = test_case["test_case_id"]

            if test_id in seen_ids:

                raise ValueError(
                    f"Duplicate test case ID: {test_id}"
                )

            seen_ids.add(test_id)

            if test_case["scenario_id"] not in scenario_ids:

                raise ValueError(
                    f"Unknown scenario in {test_id}"
                )

            if not test_case["automation_supported"]:

                if test_case["steps"]:

                    raise ValueError(
                        f"Manual case contains automation "
                        f"steps: {test_id}"
                    )

                continue

            steps = test_case["steps"]

            if not steps:

                raise ValueError(
                    f"No automation steps: {test_id}"
                )

            if steps[0].get("action") != "navigate":

                raise ValueError(
                    f"First step must navigate: {test_id}"
                )

            has_assertion = False

            for step in steps:

                action = step.get("action")

                if action not in self.supported_actions:

                    raise ValueError(
                        f"Unsupported action: {action}"
                    )

                required_fields = (
                    self.supported_actions[action]
                )

                expected_fields = {
                    "action",
                    *required_fields
                }

                if set(step) != expected_fields:

                    raise ValueError(
                        f"Invalid action fields: {action}"
                    )

                if "selector" in step:

                    if step["selector"] not in allowed_locators:

                        raise ValueError(
                            f"Unknown locator: "
                            f"{step['selector']}"
                        )

                if action == "navigate":

                    if step["url"] != context["website_url"]:

                        raise ValueError(
                            "Navigation URL is not allowed"
                        )

                if action.startswith("assert_"):

                    has_assertion = True

            if not has_assertion:

                raise ValueError(
                    f"No assertion found: {test_id}"
                )

        return test_cases

    def generate(
        self,
        context,
        scenario_data,
        requirements="",
        max_cases=10,
        extra_locators=None,
        boundary_test_data=None
    ):

        if not 1 <= max_cases <= 30:

            raise ValueError(
                "Test case count must be between 1 and 30"
            )

        if context["source_scan_id"] != scenario_data[
            "source_scan_id"
        ]:

            raise ValueError(
                "Scan and scenario reports do not match"
            )

        prompt = (
            self.prompt_builder.build_test_case_prompt(
                website_context=context,
                scenarios=scenario_data["test_scenarios"],
                supported_actions=self.supported_actions,
                requirements=requirements,
                max_cases=max_cases,
                boundary_test_data=boundary_test_data
            )
        )

        print("Sending test case prompt to Gemini...")

        response = self.ai.generate_response(
            prompt,
            json_mode=True
        )

        print("AI response received")

        print("Validating generated test cases...")

        test_cases = self.validate_test_cases(
            response=response,
            context=context,
            scenario_data=scenario_data,
            max_cases=max_cases,
            extra_locators=extra_locators
        )

        for test_case in test_cases:

            test_case["approval_status"] = "PENDING"

        return {
            "project_name": "BugPilot AI",

            "generation_id": (
                "TCGEN_" + uuid4().hex.upper()
            ),

            "source_scan_id": context["source_scan_id"],

            "source_scenario_generation_id": (
                scenario_data["generation_id"]
            ),

            "application_name": (
                context["application_name"]
            ),

            "base_url": context["website_url"],

            "module": scenario_data["module"],

            "ai_model": self.ai.model,

            "generated_at": (
                datetime.now().astimezone().isoformat()
            ),

            "review_status": "PENDING",

            "test_cases": test_cases
        }

    def generate_summary(self, result):

        cases = result["test_cases"]

        return {
            "total_test_cases": len(cases),

            "positive": sum(
                case["type"] == "Positive"
                for case in cases
            ),

            "negative": sum(
                case["type"] == "Negative"
                for case in cases
            ),

            "automation_supported": sum(
                case["automation_supported"]
                for case in cases
            ),

            "manual_only": sum(
                not case["automation_supported"]
                for case in cases
            ),

            "requires_review": sum(
                case["requires_review"]
                for case in cases
            ),

            "pending_approval": len(cases)
        }

    def save_test_cases(self, result):

        output_dir = Path("generated_test_cases")

        output_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        result["summary"] = self.generate_summary(
            result
        )

        output_path = output_dir / (
            f"{result['generation_id']}_test_cases.json"
        )

        with open(
            output_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                result,
                file,
                indent=4,
                ensure_ascii=False
            )

        return output_path