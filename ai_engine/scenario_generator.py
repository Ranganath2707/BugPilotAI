import json
from pathlib import Path
from datetime import datetime
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, Field

from ai_engine.llm_client import GeminiClient
from ai_engine.prompt_builder import PromptBuilder


class TestScenario(BaseModel):

    scenario_id: str = Field(min_length=1)
    title: str = Field(min_length=1)
    description: str = Field(min_length=1)

    type: Literal["Positive", "Negative"]

    technique: str = Field(min_length=1)

    priority: Literal["High", "Medium", "Low"]

    related_elements: list[str] = Field(min_length=1)

    expected_behavior: str = Field(min_length=1)

    requires_review: bool


class ScenarioResponse(BaseModel):

    application_name: str
    module: str

    test_scenarios: list[TestScenario] = Field(
        min_length=1
    )


class ScenarioGenerator:

    def __init__(self):

        self.ai = GeminiClient()
        self.prompt_builder = PromptBuilder()

    def load_website_context(self, file_path):

        with open(
            file_path,
            "r",
            encoding="utf-8"
        ) as file:

            context = json.load(file)

        if not context.get("elements"):
            raise ValueError(
                "No usable website elements found"
            )

        return context

    def validate_scenarios(
        self,
        response,
        website_context,
        max_scenarios
    ):

        validated = ScenarioResponse.model_validate_json(
            response
        )

        valid_element_ids = {
            element["element_id"]
            for element in website_context["elements"]
        }

        scenario_ids = set()
        scenario_titles = set()

        if len(validated.test_scenarios) > max_scenarios:
            raise ValueError(
                "AI generated more scenarios than requested"
            )

        for scenario in validated.test_scenarios:

            if scenario.scenario_id in scenario_ids:

                raise ValueError(
                    f"Duplicate scenario ID: "
                    f"{scenario.scenario_id}"
                )

            scenario_ids.add(scenario.scenario_id)

            title = scenario.title.strip().lower()

            if title in scenario_titles:
                raise ValueError(
                    f"Duplicate scenario title: "
                    f"{scenario.title}"
                )

            scenario_titles.add(title)

            for element_id in scenario.related_elements:

                if element_id not in valid_element_ids:

                    raise ValueError(
                        f"Unknown element ID: {element_id}"
                    )

        return validated.model_dump()

    def generate(
        self,
        website_context,
        requirements="",
        max_scenarios=15
    ):

        prompt = self.prompt_builder.build_scenario_prompt(
            website_context=website_context,
            requirements=requirements,
            max_scenarios=max_scenarios
        )

        print("Sending website context to Gemini...")

        response = self.ai.generate_response(
            prompt,
            json_mode=True
        )

        print("AI response received")
        print("Validating generated scenarios...")

        scenarios = self.validate_scenarios(
            response,
            website_context,
            max_scenarios
        )

        scenarios["application_name"] = (
            website_context["application_name"]
        )

        for scenario in scenarios["test_scenarios"]:
            scenario["approval_status"] = "PENDING"

        result = {
            "project_name": "BugPilot AI",
            "generation_id": (
                "GEN_" + uuid4().hex.upper()
            ),
            "generated_at": (
                datetime.now().astimezone().isoformat()
            ),
            "source_scan_id": website_context.get(
                "source_scan_id"
            ),
            "website_url": website_context.get(
                "website_url"
            ),
            "ai_model": self.ai.model,
            "review_status": "PENDING",
            **scenarios
        }

        return result

    def generate_summary(self, result):

        scenarios = result["test_scenarios"]

        return {
            "total_scenarios": len(scenarios),

            "positive": sum(
                s["type"] == "Positive"
                for s in scenarios
            ),

            "negative": sum(
                s["type"] == "Negative"
                for s in scenarios
            ),

            "high_priority": sum(
                s["priority"] == "High"
                for s in scenarios
            ),

            "medium_priority": sum(
                s["priority"] == "Medium"
                for s in scenarios
            ),

            "low_priority": sum(
                s["priority"] == "Low"
                for s in scenarios
            ),

            "requires_review": sum(
                s["requires_review"]
                for s in scenarios
            ),

            "pending_approval": len(scenarios)
        }

    def save_scenarios(self, result):

        output_dir = Path("generated_scenarios")

        output_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        output_path = output_dir / (
            f"{result['generation_id']}_scenarios.json"
        )

        result["summary"] = self.generate_summary(
            result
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