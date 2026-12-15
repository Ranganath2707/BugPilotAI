import json
import re
from pathlib import Path

from ai_engine.coverage_analyzer import CoverageAnalyzer


class CoverageService:

    def load_report(self, directory, generation_id, prefix, suffix):

        if not re.fullmatch(
            rf"{prefix}_[A-F0-9]{{32}}",
            generation_id
        ):
            raise ValueError("Invalid generation ID.")

        file_path = (
            Path(directory)
            / f"{generation_id}_{suffix}.json"
        )

        with open(file_path, "r", encoding="utf-8") as file:
            report = json.load(file)

        if report.get("generation_id") != generation_id:
            raise ValueError("Report ID mismatch.")

        return report

    def analyze_coverage(
        self,
        scenario_generation_id,
        test_case_generation_id
    ):

        scenario_data = self.load_report(
            "generated_scenarios",
            scenario_generation_id,
            "GEN",
            "scenarios"
        )

        case_data = self.load_report(
            "generated_test_cases",
            test_case_generation_id,
            "TCGEN",
            "test_cases"
        )

        if case_data.get("source_scenario_generation_id") != scenario_generation_id:
            raise ValueError("Scenario generation mismatch.")

        if case_data.get("source_scan_id") != scenario_data.get("source_scan_id"):
            raise ValueError("Source scan mismatch.")

        analyzer = CoverageAnalyzer()

        result = analyzer.analyze(
            scenario_data,
            case_data
        )

        output_dir = Path("coverage_reports")
        output_dir.mkdir(parents=True, exist_ok=True)

        coverage_id = result["coverage_id"]

        output_path = output_dir / f"{coverage_id}_report.json"

        with open(output_path, "w", encoding="utf-8") as file:
            json.dump(result, file, indent=4, ensure_ascii=False)

        return {
            "success": True,
            "message": "Coverage analysis completed successfully.",
            "data": {
                **result,
                "report_file": str(output_path)
            }
        }