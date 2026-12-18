import json
import re
from defect_engine.defect_generator import DefectGenerator
from defect_engine.severity_classifier import SeverityClassifier
from defect_engine.evidence_manager import EvidenceManager
from database.repositories.defect_adapter import DefectAdapter


from pathlib import Path

from backend.app.services.execution_service import (
    ExecutionService
)

from defect_engine.failure_analyzer import (
    FailureAnalyzer
)


class DefectService:

    def __init__(self):

        self.execution_service = ExecutionService()

        self.failure_dir = Path("failure_reports")

        self.failure_dir.mkdir(
            parents=True,
            exist_ok=True
        )

    @staticmethod
    def load_json(file_path):

        if not file_path.is_file():
            raise FileNotFoundError("Report not found.")

        with open(
            file_path,
            "r",
            encoding="utf-8"
        ) as file:

            return json.load(file)

    @staticmethod
    def save_json(file_path, data):

        file_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with open(
            file_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                data,
                file,
                indent=4,
                ensure_ascii=False
            )

        return str(file_path)

    def analyze_failures(self, execution_id):

        execution_response = (
            self.execution_service.get_report(
                execution_id
            )
        )

        execution_report = execution_response["data"]

        analyzer = FailureAnalyzer()

        analysis_report = analyzer.analyze_report(
            execution_report
        )

        analysis_report["source_execution_id"] = (
            execution_id
        )

        analysis_report["source_execution_report"] = str(
            Path("reports") /
            f"execution_report_{execution_id}.json"
        )

        analysis_id = analysis_report["analysis_id"]

        report_path = (
            self.failure_dir /
            f"{analysis_id}_report.json"
        )

        self.save_json(
            report_path,
            analysis_report
        )

        return {
            "success": True,
            "message": "Failure analysis completed.",
            "data": {
                **analysis_report,
                "report_file": str(report_path)
            }
        }

    def get_failure_report(self, analysis_id):

        if not re.fullmatch(
            r"FA_[A-F0-9]{32}",
            analysis_id
        ):
            raise ValueError("Invalid analysis ID.")

        report_path = (
            self.failure_dir /
            f"{analysis_id}_report.json"
        )

        report = self.load_json(report_path)

        if report.get("analysis_id") != analysis_id:
            raise ValueError("Analysis ID mismatch.")

        return {
            "success": True,
            "message": "Failure report retrieved.",
            "data": {
                **report,
                "report_file": str(report_path)
            }
        }
    def generate_defects(
        self,
        analysis_id,
        requirements="",
        max_failures=10,
        allow_ai=False
    ):

        if not allow_ai:
            raise PermissionError(
                "AI generation requires explicit permission."
            )

        analysis_response = self.get_failure_report(
            analysis_id
        )

        failure_report = analysis_response["data"]

        if not failure_report.get("failures"):
            raise ValueError(
                "No failures available for defect generation."
            )

        generator = DefectGenerator()

        defect_report = generator.generate_report(
            failure_report,
            requirements=requirements,
            max_failures=max_failures
        )

        defect_report["source_execution_id"] = (
            failure_report.get("source_execution_id")
        )

        for defect in defect_report.get("defects", []):

            defect["source_execution_report"] = (
                failure_report.get("source_execution_report")
            )

            defect["source_execution_id"] = (
                failure_report.get("source_execution_id")
            )

        generation_id = defect_report["generation_id"]

        report_path = (
            Path("generated_defects") /
            f"{generation_id}_defects.json"
        )

        self.save_json(
            report_path,
            defect_report
        )

        return {
            "success": True,
            "message": "Defect generation request processed.",
            "data": {
                **defect_report,
                "report_file": str(report_path)
            }
        }

    def get_defect_generation_report(self, generation_id):

        if not re.fullmatch(
            r"DEFGEN_[A-F0-9]{32}",
            generation_id
        ):
            raise ValueError("Invalid generation ID.")

        report_path = (
            Path("generated_defects") /
            f"{generation_id}_defects.json"
        )

        report = self.load_json(report_path)

        if report.get("generation_id") != generation_id:
            raise ValueError("Generation ID mismatch.")

        return {
            "success": True,
            "message": "Defect generation report retrieved.",
            "data": {
                **report,
                "report_file": str(report_path)
            }
        }
    def classify_defects(self, generation_id):

        generation_response = (
            self.get_defect_generation_report(
                generation_id
            )
        )

        defect_report = generation_response["data"]

        if not defect_report.get("defects"):
            raise ValueError(
                "No defect drafts available for classification."
            )

        classifier = SeverityClassifier()

        classification_report = (
            classifier.classify_report(
                defect_report
            )
        )

        classification_report["source_execution_id"] = (
            defect_report.get("source_execution_id")
        )

        classification_report["source_defect_report"] = (
            defect_report.get("report_file")
        )

        classification_id = (
            classification_report["classification_id"]
        )

        report_path = (
            Path("classified_defects") /
            f"{classification_id}_report.json"
        )

        self.save_json(
            report_path,
            classification_report
        )

        return {
            "success": True,
            "message": "Defect classification completed.",
            "data": {
                **classification_report,
                "report_file": str(report_path)
            }
        }

    def get_classification_report(
        self,
        classification_id
    ):

        if not re.fullmatch(
            r"CLASS_[A-F0-9]{32}",
            classification_id
        ):
            raise ValueError(
                "Invalid classification ID."
            )

        report_path = (
            Path("classified_defects") /
            f"{classification_id}_report.json"
        )

        report = self.load_json(report_path)

        if report.get("classification_id") != classification_id:
            raise ValueError(
                "Classification ID mismatch."
            )

        return {
            "success": True,
            "message": "Classification report retrieved.",
            "data": {
                **report,
                "report_file": str(report_path)
            }
        }
    def manage_evidence(self, classification_id):

        classification_response = (
            self.get_classification_report(
                classification_id
            )
        )

        classification_report = (
            classification_response["data"]
        )

        if not classification_report.get("defects"):
            raise ValueError(
                "No defects available for evidence processing."
            )

        manager = EvidenceManager()

        evidence_report = manager.generate_report(
            classification_report
        )

        evidence_report["source_execution_id"] = (
            classification_report.get("source_execution_id")
        )

        evidence_report["source_classification_report"] = (
            classification_report.get("report_file")
        )

        evidence_report_id = (
            evidence_report["evidence_report_id"]
        )

        report_path = (
            Path("evidence_reports") /
            f"{evidence_report_id}_report.json"
        )

        self.save_json(
            report_path,
            evidence_report
        )

        return {
            "success": True,
            "message": "Evidence processing completed.",
            "data": {
                **evidence_report,
                "report_file": str(report_path)
            }
        }

    def get_evidence_report(
        self,
        evidence_report_id
    ):

        if not re.fullmatch(
            r"EVR_[A-F0-9]{32}",
            evidence_report_id
        ):
            raise ValueError(
                "Invalid evidence report ID."
            )

        report_path = (
            Path("evidence_reports") /
            f"{evidence_report_id}_report.json"
        )

        report = self.load_json(report_path)

        if report.get("evidence_report_id") != evidence_report_id:
            raise ValueError(
                "Evidence report ID mismatch."
            )

        return {
            "success": True,
            "message": "Evidence report retrieved.",
            "data": {
                **report,
                "report_file": str(report_path)
            }
        }
    def import_defects(self, evidence_report_id, project_id):

        evidence_response = self.get_evidence_report(
            evidence_report_id
        )

        evidence_report = evidence_response["data"]

        if not evidence_report.get("defects"):
            raise ValueError(
                "No defects available for database import."
            )

        manager = DefectAdapter()

        result = manager.import_report(
            project_id=project_id,
            report=evidence_report
        )

        return {
            "success": result["errors"] == 0,
            "message": (
                "PostgreSQL defect import completed."
                if result["errors"] == 0
                else "Defect import completed with errors."
            ),
            "data": {
                "evidence_report_id": evidence_report_id,
                "database": "PostgreSQL",
                "project_id": project_id,
                "import_result": result
            }
        }

    def list_defects(
        self,
        status=None,
        severity=None,
        priority=None,
        search=None,
        project_id=None
    ):

        manager = DefectAdapter()

        defects = manager.list_defects(
            status=status,
            severity=severity,
            priority=priority,
            search=search,
            project_id=project_id
        )

        return {
            "success": True,
            "message": "Defects retrieved successfully.",
            "data": {
                "database": "PostgreSQL",
                "total_defects": len(defects),
                "defects": defects
            }
        }

    def get_defect_details(self, defect_id):

        if not re.fullmatch(
            r"DEF_[A-F0-9]{12}", defect_id
        ):
            raise ValueError("Invalid defect ID.")

        manager = DefectAdapter()

        try:

            defect = manager.get_defect_details(
                defect_id
            )

        except ValueError as error:

            if str(error) == f"Defect not found: {defect_id}":
                raise FileNotFoundError(
                    str(error)
                ) from error

            raise

        if not defect:
            raise FileNotFoundError(
                f"Defect not found: {defect_id}"
            )

        return {
            "success": True,
            "message": "Defect details retrieved successfully.",
            "data": {
                "defect": defect
            }
        }
    def review_defect(
        self,
        defect_id,
        decision,
        reviewer,
        comments
    ):

        self.get_defect_details(defect_id)

        manager = DefectAdapter()

        result = manager.review_defect(
            defect_id,
            decision,
            reviewer,
            comments
        )

        return {
            "success": True,
            "message": "Defect review completed.",
            "data": {
                "result": result,
                "defect": manager.get_defect_details(
                    defect_id
                )
            }
        }

    def assign_defect(
        self,
        defect_id,
        developer,
        changed_by
    ):

        self.get_defect_details(defect_id)

        manager = DefectAdapter()

        result = manager.assign_defect(
            defect_id,
            developer,
            changed_by
        )

        return {
            "success": True,
            "message": "Defect assigned successfully.",
            "data": {
                "result": result,
                "defect": manager.get_defect_details(
                    defect_id
                )
            }
        }

    def update_defect_status(
        self,
        defect_id,
        new_status,
        changed_by,
        comments
    ):

        self.get_defect_details(defect_id)

        manager = DefectAdapter()

        result = manager.update_status(
            defect_id,
            new_status,
            changed_by,
            comments
        )

        return {
            "success": True,
            "message": "Defect status updated.",
            "data": {
                "result": result,
                "defect": manager.get_defect_details(
                    defect_id
                )
            }
        }

    def get_defect_history(self, defect_id):

        self.get_defect_details(defect_id)

        manager = DefectAdapter()

        history = manager.get_history(defect_id)

        return {
            "success": True,
            "message": "Defect history retrieved.",
            "data": {
                "defect_id": defect_id,
                "total_history_records": len(history),
                "history": history
            }
        }

    def get_defect_statistics(self, project_id=None):

        manager = DefectAdapter()

        statistics = manager.get_statistics(
            project_id=project_id
        )

        return {
            "success": True,
            "message": "Defect statistics retrieved.",
            "data": statistics
        }