from sqlalchemy import select, func

from database.postgres_connection import SessionLocal

from database.models import (
    Project,
    WebsiteScan,
    TestScenario,
    TestCase,
    TestExecution,
    ExecutionResult,
    Defect,
    Evidence
)


class DashboardRepository:

    @staticmethod
    def count_records(db, model, *conditions):

        statement = select(
            func.count()
        ).select_from(model)

        if conditions:
            statement = statement.where(*conditions)

        return db.scalar(statement) or 0

    @staticmethod
    def get_distribution(db, column):

        statement = select(
            column,
            func.count()
        ).group_by(column)

        rows = db.execute(statement).all()

        return {
            str(key): count
            for key, count in rows
        }

    def get_dashboard_statistics(self):

        with SessionLocal() as db:

            # Project statistics

            total_projects = self.count_records(
                db, Project
            )

            active_projects = self.count_records(
                db, Project,
                Project.status == "ACTIVE"
            )

            archived_projects = self.count_records(
                db, Project,
                Project.status == "ARCHIVED"
            )

            inactive_projects = self.count_records(
                db, Project,
                Project.status == "INACTIVE"
            )

            # Website scan statistics

            total_scans = self.count_records(
                db, WebsiteScan
            )

            # Scenario statistics

            total_scenarios = self.count_records(
                db, TestScenario
            )

            scenario_distribution = self.get_distribution(
                db, TestScenario.scenario_type
            )

            # Test case statistics

            total_test_cases = self.count_records(
                db, TestCase
            )

            approval_distribution = self.get_distribution(
                db, TestCase.approval_status
            )

            automation_supported = self.count_records(
                db, TestCase,
                TestCase.automation_supported.is_(True)
            )

            # Execution statistics

            total_executions = self.count_records(
                db, TestExecution
            )

            total_results = self.count_records(
                db, ExecutionResult
            )

            execution_distribution = self.get_distribution(
                db, ExecutionResult.status
            )

            passed = execution_distribution.get(
                "PASS", 0
            )

            failed = execution_distribution.get(
                "FAIL", 0
            )

            errors = execution_distribution.get(
                "ERROR", 0
            )

            executed = passed + failed + errors

            pass_percentage = (
                round(passed / executed * 100, 2)
                if executed else 0.0
            )

            # Defect statistics

            total_defects = self.count_records(
                db, Defect
            )

            defect_status = self.get_distribution(
                db, Defect.status
            )

            severity_distribution = self.get_distribution(
                db, Defect.severity
            )

            priority_distribution = self.get_distribution(
                db, Defect.priority
            )

            issue_distribution = self.get_distribution(
                db, Defect.issue_type
            )

            # Evidence statistics

            total_evidence = self.count_records(
                db, Evidence
            )

            verified_evidence = self.count_records(
                db, Evidence,
                Evidence.integrity_verified.is_(True)
            )

            return {

                "projects": {
                    "total": total_projects,
                    "active": active_projects,
                    "inactive": inactive_projects,
                    "archived": archived_projects
                },

                "website_scans": {
                    "total": total_scans
                },

                "test_scenarios": {
                    "total": total_scenarios,
                    "type_distribution":
                        scenario_distribution
                },

                "test_cases": {
                    "total": total_test_cases,
                    "approved":
                        approval_distribution.get(
                            "APPROVED", 0
                        ),
                    "rejected":
                        approval_distribution.get(
                            "REJECTED", 0
                        ),
                    "pending":
                        approval_distribution.get(
                            "PENDING", 0
                        ),
                    "automation_supported":
                        automation_supported,
                    "manual_only":
                        total_test_cases -
                        automation_supported
                },

                "executions": {
                    "total_runs": total_executions,
                    "total_results": total_results,
                    "passed": passed,
                    "failed": failed,
                    "errors": errors,
                    "not_executed":
                        execution_distribution.get(
                            "NOT_EXECUTED", 0
                        ),
                    "pass_percentage":
                        pass_percentage
                },

                "defects": {
                    "total_records": total_defects,
                    "status_distribution":
                        defect_status,
                    "severity_distribution":
                        severity_distribution,
                    "priority_distribution":
                        priority_distribution,
                    "issue_type_distribution":
                        issue_distribution
                },

                "evidence": {
                    "total": total_evidence,
                    "recorded_as_verified":
                        verified_evidence
                }
            }