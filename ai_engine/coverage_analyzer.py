import json

from pathlib import Path
from collections import Counter
from datetime import datetime
from uuid import uuid4


class CoverageAnalyzer:

    def load_json(self, file_path):

        with open(file_path, "r", encoding="utf-8") as file:
            return json.load(file)

    def calculate_percentage(self, count, total):

        if total == 0:
            return 0.0

        return round((count / total) * 100, 2)

    def analyze(self, scenario_data, case_data):

        if scenario_data["generation_id"] != case_data[
            "source_scenario_generation_id"
        ]:
            raise ValueError(
                "Scenario and test case reports do not match"
            )

        scenarios = scenario_data["test_scenarios"]
        test_cases = case_data["test_cases"]

        total_scenarios = len(scenarios)
        total_cases = len(test_cases)

        scenario_ids = {
            scenario["scenario_id"]
            for scenario in scenarios
        }

        covered_ids = {
            case["scenario_id"]
            for case in test_cases
        }

        unknown_ids = covered_ids - scenario_ids

        if unknown_ids:
            raise ValueError(
                f"Unknown scenario IDs: {unknown_ids}"
            )

        covered_scenarios = []
        uncovered_scenarios = []

        for scenario in scenarios:

            scenario_info = {
                "scenario_id": scenario["scenario_id"],
                "title": scenario["title"],
                "type": scenario["type"],
                "priority": scenario["priority"]
            }

            if scenario["scenario_id"] in covered_ids:

                covered_scenarios.append(scenario_info)

            else:

                uncovered_scenarios.append(scenario_info)

        positive_cases = sum(
            case["type"] == "Positive"
            for case in test_cases
        )

        negative_cases = sum(
            case["type"] == "Negative"
            for case in test_cases
        )

        automation_supported = sum(
            case["automation_supported"]
            for case in test_cases
        )

        manual_only = total_cases - automation_supported

        priority_distribution = dict(
            Counter(
                case["priority"]
                for case in test_cases
            )
        )

        technique_distribution = dict(
            Counter(
                case["technique"]
                for case in test_cases
            )
        )

        approval_distribution = dict(
            Counter(
                case.get("approval_status", "PENDING")
                for case in test_cases
            )
        )

        type_coverage = {}

        for test_type in ["Positive", "Negative"]:

            matching_ids = {
                scenario["scenario_id"]
                for scenario in scenarios
                if scenario["type"] == test_type
            }

            covered_count = len(
                matching_ids & covered_ids
            )

            type_coverage[test_type] = {
                "total_scenarios": len(matching_ids),
                "covered_scenarios": covered_count,
                "coverage_percentage":
                    self.calculate_percentage(
                        covered_count,
                        len(matching_ids)
                    )
            }

        recommendations = []

        if positive_cases == 0:

            recommendations.append(
                "Generate positive test cases."
            )

        if negative_cases == 0:

            recommendations.append(
                "Generate negative test cases."
            )

        if uncovered_scenarios:

            recommendations.append(
                "Generate test cases for uncovered scenarios."
            )

        if manual_only > 0:

            recommendations.append(
                "Review manual-only cases for possible "
                "automation improvements."
            )

        if approval_distribution.get("PENDING", 0) > 0:

            recommendations.append(
                "Review pending test cases before execution."
            )

        return {
            "project_name": "BugPilot AI",

            "coverage_id": (
                "COV_" + uuid4().hex.upper()
            ),

            "application_name":
                case_data["application_name"],

            "generated_at":
                datetime.now().astimezone().isoformat(),

            "source_scenario_generation_id":
                scenario_data["generation_id"],

            "source_test_case_generation_id":
                case_data["generation_id"],

            "summary": {

                "total_scenarios": total_scenarios,

                "total_test_cases": total_cases,

                "covered_scenarios":
                    len(covered_scenarios),

                "uncovered_scenarios":
                    len(uncovered_scenarios),

                "scenario_coverage_percentage":
                    self.calculate_percentage(
                        len(covered_scenarios),
                        total_scenarios
                    ),

                "positive_test_cases": positive_cases,

                "negative_test_cases": negative_cases,

                "positive_percentage":
                    self.calculate_percentage(
                        positive_cases,
                        total_cases
                    ),

                "negative_percentage":
                    self.calculate_percentage(
                        negative_cases,
                        total_cases
                    ),

                "automation_supported":
                    automation_supported,

                "manual_only": manual_only,

                "automation_percentage":
                    self.calculate_percentage(
                        automation_supported,
                        total_cases
                    )
            },

            "scenario_type_coverage": type_coverage,

            "priority_distribution":
                priority_distribution,

            "technique_distribution":
                technique_distribution,

            "approval_distribution":
                approval_distribution,

            "covered_scenarios":
                covered_scenarios,

            "uncovered_scenarios":
                uncovered_scenarios,

            "recommendations":
                recommendations
        }

    def save_report(self, report):

        output_dir = Path("coverage_reports")

        output_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        output_path = output_dir / (
            f"{report['coverage_id']}_report.json"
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