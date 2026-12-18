from sqlalchemy import select

from database.postgres_connection import SessionLocal

from database.models import (
    Project,
    WebsiteScan
)

from database.repositories.testing_repository import (
    TestingRepository
)


class AIRepository:

    def __init__(self):

        self.testing_repository = TestingRepository()

    def validate_project_scan(
        self,
        project_id,
        scan_report
    ):

        with SessionLocal() as db:

            project = db.get(Project, project_id)

            if project is None:
                raise ValueError("Project not found.")

            if project.status != "ACTIVE":
                raise ValueError("Project must be active.")

            scan = db.scalar(
                select(WebsiteScan).where(
                    WebsiteScan.scan_id
                    == scan_report["scan_id"]
                )
            )

            if scan is None:
                raise ValueError(
                    "Scan is not stored in PostgreSQL."
                )

            if scan.project_id != project_id:
                raise ValueError(
                    "Scan belongs to another project."
                )

            if scan.website_url != project.website_url:
                raise ValueError(
                    "Project website URL mismatch."
                )

            if scan.scan_data != scan_report:
                raise ValueError(
                    "Scan report content mismatch."
                )

    def save_scenarios(
        self,
        project_id,
        scan_report,
        scenario_report
    ):

        self.validate_project_scan(
            project_id,
            scan_report
        )

        empty_case_report = {
            "source_scan_id": scan_report["scan_id"],
            "source_scenario_generation_id":
                scenario_report["generation_id"],
            "test_cases": []
        }

        summary = (
            self.testing_repository.import_testing_data(
                project_id=project_id,
                scan_report=scan_report,
                scenario_report=scenario_report,
                case_report=empty_case_report
            )
        )

        return {
            "status": "SAVED",
            "project_id": project_id,
            **summary
        }

    def save_test_cases(
        self,
        project_id,
        scan_report,
        scenario_report,
        case_report
    ):

        self.validate_project_scan(
            project_id,
            scan_report
        )

        summary = (
            self.testing_repository.import_testing_data(
                project_id=project_id,
                scan_report=scan_report,
                scenario_report=scenario_report,
                case_report=case_report
            )
        )

        return {
            "status": "SAVED",
            "project_id": project_id,
            **summary
        }