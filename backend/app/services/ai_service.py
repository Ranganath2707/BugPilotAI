import json
from pathlib import Path
from ai_engine.test_data_generator import TestDataGenerator
from ai_engine.scan_preprocessor import ScanPreprocessor
from ai_engine.scenario_generator import ScenarioGenerator
from ai_engine.test_case_generator import TestCaseGenerator

from backend.app.services.scanner_service import ScannerService


class AIService:

    def __init__(self):

        self.scanner_service = ScannerService()
        self.preprocessor = ScanPreprocessor()

    def preprocess_scan(self, scan_id):

        scan_report = self.scanner_service.get_report(
            scan_id
        )

        processed_data = self.preprocessor.preprocess(
            scan_report
        )

        return {
            "success": True,
            "message": "Scan preprocessed successfully.",
            "data": processed_data
        }

    def generate_scenarios(
        self,
        scan_id,
        requirements="",
        max_scenarios=15,
        allow_ai=False
    ):

        if not allow_ai:
            raise ValueError(
                "AI generation permission is required."
            )

        website_context = self.preprocess_scan(
            scan_id
        )["data"]

        generator = ScenarioGenerator()

        result = generator.generate(
            website_context=website_context,
            requirements=requirements,
            max_scenarios=max_scenarios
        )

        summary = generator.generate_summary(result)

        generator.save_scenarios(result)

        return {
            "success": True,
            "message": "AI test scenarios generated successfully.",
            "data": {
                **result,
                "summary": summary
            }
        }

    def generate_test_cases(
        self,
        scan_id,
        scenario_generation_id,
        requirements="",
        max_cases=10,
        extra_locators=None,
        test_data_generation_id=None,
        allow_ai=False
    ):

        if not allow_ai:
            raise ValueError(
                "AI generation permission is required."
            )

        context = self.preprocess_scan(
            scan_id
        )["data"]

        scenario_file = (
            Path("generated_scenarios")
            / f"{scenario_generation_id}_scenarios.json"
        )

        with open(
            scenario_file,
            "r",
            encoding="utf-8"
        ) as file:

            scenario_data = json.load(file)

        if scenario_data["source_scan_id"] != scan_id:

            raise ValueError(
                "Scenario report does not match the scan."
            )

        boundary_test_data = None

        if test_data_generation_id:

            test_data_file = (
                Path("generated_test_data")
                / f"{test_data_generation_id}_test_data.json"
            )

            with open(
                test_data_file,
                "r",
                encoding="utf-8"
            ) as file:

                boundary_test_data = json.load(file)

            if boundary_test_data["source_scan_id"] != scan_id:

                raise ValueError(
                    "Test data does not match the scan."
                )

        generator = TestCaseGenerator()

        result = generator.generate(
            context=context,
            scenario_data=scenario_data,
            requirements=requirements,
            max_cases=max_cases,
            extra_locators=extra_locators,
            boundary_test_data=boundary_test_data
        )

        summary = generator.generate_summary(result)

        generator.save_test_cases(result)

        return {
            "success": True,
            "message": "AI test cases generated successfully.",
            "data": {
                **result,
                "summary": summary
            }
        }
    def generate_test_data(self, scan_id):

        context = self.preprocess_scan(
            scan_id
        )["data"]

        generator = TestDataGenerator()

        result = generator.generate(context)

        output_path = generator.save_report(result)

        return {
            "success": True,
            "message": "Test data generated successfully.",
            "data": {
                **result,
                "report_file": str(output_path)
            }
        }