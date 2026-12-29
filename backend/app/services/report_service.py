import json
import re
from pathlib import Path

from export_engine.excel_exporter import ExcelExporter
from export_engine.pdf_exporter import PDFExporter
from traceability_engine.rtm_generator import RTMGenerator
from traceability_engine.defect_linker import DefectLinker

from backend.app.services.execution_service import ExecutionService


class ReportService:

    def __init__(self):

        self.execution_service = ExecutionService()

        self.scenario_dir = Path("generated_scenarios")
        self.test_case_dir = Path("generated_test_cases")

        self.excel_dir = Path("excel_reports")
        self.pdf_dir = Path("pdf_reports")
        self.rtm_dir = Path("rtm_reports")

        for directory in [
            self.excel_dir,
            self.pdf_dir,
            self.rtm_dir
        ]:
            directory.mkdir(parents=True, exist_ok=True)

    @staticmethod
    def load_json(file_path):

        file_path = Path(file_path)

        if not file_path.exists():
            raise FileNotFoundError(
                f"File not found: {file_path}"
            )

        with open(file_path, "r", encoding="utf-8") as file:
            return json.load(file)

    def get_scenario_file(self, generation_id):

        if not re.fullmatch(
            r"GEN_[A-F0-9]{32}", generation_id
        ):
            raise ValueError("Invalid scenario generation ID.")

        file_path = (
            self.scenario_dir
            / f"{generation_id}_scenarios.json"
        )

        if not file_path.exists():
            raise FileNotFoundError(
                "Scenario report not found."
            )

        return file_path

    def get_test_case_file(self, generation_id):

        if not re.fullmatch(
            r"TCGEN_[A-F0-9]{32}", generation_id
        ):
            raise ValueError("Invalid test case generation ID.")

        file_path = (
            self.test_case_dir
            / f"{generation_id}_test_cases.json"
        )

        if not file_path.exists():
            raise FileNotFoundError(
                "Test case report not found."
            )

        return file_path

    def get_execution_file(self, execution_id):

        if not re.fullmatch(
            r"EXEC_[A-F0-9]{32}", execution_id
        ):
            raise ValueError("Invalid execution ID.")

        file_path = (
            Path("reports")
            / f"execution_report_{execution_id}.json"
        )

        if not file_path.exists():
            raise FileNotFoundError(
                "Execution report not found."
            )

        return file_path

    @staticmethod
    def get_file_details(file_path):

        file_path = Path(file_path)

        if not file_path.is_file():
            raise FileNotFoundError(
                "Generated report file not found."
            )

        return {
            "file_name": file_path.name,
            "file_path": str(file_path),
            "file_type": file_path.suffix.lstrip("."),
            "file_size_bytes": file_path.stat().st_size,
            "file_size_kb": round(
                file_path.stat().st_size / 1024, 2
            )
        }

    def generate_excel_report(
        self,
        scenario_generation_id,
        test_case_generation_id,
        execution_id
    ):

        scenario_file = self.get_scenario_file(
            scenario_generation_id
        )

        test_case_file = self.get_test_case_file(
            test_case_generation_id
        )

        execution_file = self.get_execution_file(
            execution_id
        )

        test_case_data = self.load_json(test_case_file)
        execution_data = self.load_json(execution_file)

        if (
            test_case_data.get(
                "source_scenario_generation_id"
            )
            != scenario_generation_id
        ):
            raise ValueError(
                "Scenarios and test cases do not belong "
                "to the same generation."
            )

        if (
            execution_data.get("source_generation_id")
            != test_case_generation_id
        ):
            raise ValueError(
                "Execution report does not belong "
                "to the selected test case generation."
            )

        exporter = ExcelExporter()

        report_path = exporter.export(
            str(scenario_file),
            str(test_case_file),
            str(execution_file)
        )

        return {
            "success": True,
            "message": "Excel report generated successfully.",
            "data": {
                "report_type": "EXCEL",
                "scenario_generation_id":
                    scenario_generation_id,
                "test_case_generation_id":
                    test_case_generation_id,
                "execution_id": execution_id,
                "defect_scope": "VERIFIED_PROJECT_OR_NO_DEFECTS",
                "report": self.get_file_details(report_path)
            }
        }

    def generate_pdf_report(self, execution_id):

        execution_file = self.get_execution_file(
            execution_id
        )

        exporter = PDFExporter()

        report_path = exporter.export(
            str(execution_file)
        )

        return {
            "success": True,
            "message": "PDF report generated successfully.",
            "data": {
                "report_type": "PDF",
                "execution_id": execution_id,
                "defect_scope": "VERIFIED_PROJECT_OR_NO_DEFECTS",
                "report": self.get_file_details(report_path)
            }
        }

    def generate_rtm_report(self, execution_ids):

        if not execution_ids:
            raise ValueError(
                "At least one execution ID is required."
            )

        if len(execution_ids) != len(set(execution_ids)):
            raise ValueError(
                "Duplicate execution IDs are not allowed."
            )

        requirements_file = Path(
            "requirements/registration_requirements.json"
        )

        mapping_file = Path(
            "requirements/registration_mapping.json"
        )

        test_case_files = [
            "test_data/registration_tests.json",
            "test_data/boundary_tests.json"
        ]

        execution_files = []

        allowed_sources = {
            Path(file).resolve()
            for file in test_case_files
        }

        for execution_id in execution_ids:

            execution_file = self.get_execution_file(
                execution_id
            )

            execution_data = self.load_json(
                execution_file
            )

            source_file = execution_data.get("source_file")

            if not source_file:
                raise ValueError(
                    "Execution source file is missing."
                )

            if Path(source_file).resolve() not in allowed_sources:
                raise ValueError(
                    "RTM currently supports registration "
                    "and boundary test executions only."
                )

            execution_files.append(str(execution_file))

        generator = RTMGenerator()

        report = generator.generate(
            str(requirements_file),
            str(mapping_file),
            test_case_files,
            execution_files
        )

        linker = DefectLinker()

        report = linker.enrich_report(report)

        json_path = generator.export_json(report)

        excel_path = generator.export_excel(report)

        return {
            "success": True,
            "message": "RTM report generated successfully.",
            "data": {
                "report_type": "RTM",
                "rtm_id": report["rtm_id"],
                "execution_ids": execution_ids,
                "summary": report["summary"],
                "json_report": self.get_file_details(
                    json_path
                ),
                "excel_report": self.get_file_details(
                    excel_path
                )
            }
        }
    def get_download_file(self, report_type, filename):

        allowed_reports = {
            "excel": {
                "directory": self.excel_dir,
                "pattern": r"BugPilot_AI_Report_\d{8}_\d{6}_\d{6}\.xlsx",
                "media_type": (
                    "application/vnd.openxmlformats-"
                    "officedocument.spreadsheetml.sheet"
                )
            },
            "pdf": {
                "directory": self.pdf_dir,
                "pattern": r"BugPilot_AI_Report_\d{8}_\d{6}_\d{6}\.pdf",
                "media_type": "application/pdf"
            },
            "rtm-excel": {
                "directory": self.rtm_dir,
                "pattern": r"RTM_[A-F0-9]{32}_report\.xlsx",
                "media_type": (
                    "application/vnd.openxmlformats-"
                    "officedocument.spreadsheetml.sheet"
                )
            },
            "rtm-json": {
                "directory": self.rtm_dir,
                "pattern": r"RTM_[A-F0-9]{32}_report\.json",
                "media_type": "application/json"
            }
        }

        if report_type not in allowed_reports:
            raise ValueError("Unsupported report type.")

        config = allowed_reports[report_type]

        if not re.fullmatch(config["pattern"], filename):
            raise ValueError("Invalid report filename.")

        directory = config["directory"].resolve()

        file_path = (directory / filename).resolve()

        if file_path.parent != directory:
            raise ValueError("Invalid report path.")

        if not file_path.is_file():
            raise FileNotFoundError("Report file not found.")

        return {
            "file_path": file_path,
            "filename": filename,
            "media_type": config["media_type"]
        }
