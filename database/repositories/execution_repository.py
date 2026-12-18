from sqlalchemy import select

from database.postgres_connection import SessionLocal

from database.models import (
    Project,
    WebsiteScan,
    TestScenario,
    TestCase,
    TestExecution,
    ExecutionResult
)


class ExecutionRepository:

    def import_execution(self, project_id, report):

        execution_id = report["execution_id"]
        results = report["test_results"]

        if not results:
            raise ValueError("Execution report is empty.")

        allowed_statuses = {
            "PASS", "FAIL", "ERROR", "NOT_EXECUTED"
        }

        for result in results:
            if result["status"] not in allowed_statuses:
                raise ValueError("Invalid execution status.")

        case_ids = [
            item["test_case_id"] for item in results
        ]

        if len(case_ids) != len(set(case_ids)):
            raise ValueError("Duplicate test case IDs.")

        with SessionLocal.begin() as db:

            project = db.get(Project, project_id)

            if project is None:
                raise ValueError("Project not found.")

            existing = db.scalar(
                select(TestExecution).where(
                    TestExecution.execution_id == execution_id
                )
            )

            if existing is not None:

                if existing.project_id != project_id:
                    raise ValueError(
                        "Execution project mismatch."
                    )

                return {
                    "status": "DUPLICATE",
                    "executions_imported": 0,
                    "results_imported": 0
                }

            passed = sum(
                r["status"] == "PASS" for r in results
            )

            failed = sum(
                r["status"] == "FAIL" for r in results
            )

            errors = sum(
                r["status"] == "ERROR" for r in results
            )

            total = len(results)

            execution = TestExecution(
                execution_id=execution_id,
                project_id=project_id,
                source_generation_id=report.get(
                    "source_generation_id"
                ),
                source_review_id=report.get(
                    "source_review_id"
                ),
                status="COMPLETED",
                total_test_cases=total,
                passed=passed,
                failed=failed,
                errors=errors,
                pass_percentage=round(
                    passed / total * 100, 2
                ),
                duration_seconds=sum(
                    float(r.get("duration_seconds") or 0)
                    for r in results
                ),
                execution_data=report
            )

            db.add(execution)
            db.flush()

            linked_cases = 0

            for item in results:

                test_case = None

                generation_id = report.get(
                    "source_generation_id"
                )

                if generation_id:

                    test_case = db.scalar(
                        select(TestCase)
                        .join(
                            TestScenario,
                            TestCase.scenario_id
                            == TestScenario.id
                        )
                        .join(
                            WebsiteScan,
                            TestScenario.scan_id
                            == WebsiteScan.id
                        )
                        .where(
                            TestCase.generation_id
                            == generation_id,
                            TestCase.test_case_id
                            == item["test_case_id"],
                            WebsiteScan.project_id
                            == project_id
                        )
                    )

                if test_case is not None:
                    linked_cases += 1

                result = ExecutionResult(
                    execution_id=execution.id,
                    test_case_id=(
                        test_case.id
                        if test_case is not None
                        else None
                    ),
                    external_test_case_id=item[
                        "test_case_id"
                    ],
                    scenario=item["scenario"],
                    expected_result=item.get(
                        "expected_result"
                    ),
                    actual_result=item.get(
                        "actual_result"
                    ),
                    status=item["status"],
                    duration_seconds=float(
                        item.get("duration_seconds") or 0
                    ),
                    failed_step=item.get("failed_step"),
                    failed_action=item.get("failed_action"),
                    error_message=item.get("error"),
                    screenshot_path=item.get(
                        "screenshot_path"
                    ),
                    result_data=item
                )

                db.add(result)

            return {
                "status": "IMPORTED",
                "executions_imported": 1,
                "results_imported": total,
                "passed": passed,
                "failed": failed,
                "errors": errors,
                "linked_test_cases": linked_cases,
                "unlinked_test_cases": total - linked_cases,
                "pass_percentage": execution.pass_percentage
            }
    def validate_approved_execution(
        self,
        project_id,
        approved_report
    ):

        generation_id = approved_report.get(
            "source_generation_id"
        )

        cases = approved_report.get("test_cases", [])

        if not generation_id or not cases:
            raise ValueError(
                "Invalid approved execution report."
            )

        with SessionLocal() as db:

            project = db.get(Project, project_id)

            if project is None:
                raise ValueError("Project not found.")

            if project.status != "ACTIVE":
                raise ValueError("Project is not active.")

            if project.website_url != approved_report.get(
                "base_url"
            ):
                raise ValueError(
                    "Project website URL mismatch."
                )

            for case in cases:

                record = db.scalar(
                    select(TestCase)
                    .join(
                        TestScenario,
                        TestCase.scenario_id
                        == TestScenario.id
                    )
                    .join(
                        WebsiteScan,
                        TestScenario.scan_id
                        == WebsiteScan.id
                    )
                    .where(
                        TestCase.generation_id
                        == generation_id,

                        TestCase.test_case_id
                        == case["test_case_id"],

                        WebsiteScan.project_id
                        == project_id
                    )
                )

                if record is None:
                    raise ValueError(
                        "Test case not found: "
                        + case["test_case_id"]
                    )

                if record.approval_status != "APPROVED":
                    raise PermissionError(
                        "Test case is not approved: "
                        + case["test_case_id"]
                    )

                if not record.automation_supported:
                    raise PermissionError(
                        "Automation is not supported: "
                        + case["test_case_id"]
                    )

                if (
                    record.automation_steps
                    != case.get("steps", [])
                    or record.expected_result
                    != case.get("expected_result")
                    or record.test_data
                    != case.get("test_data", {})
                    or record.manual_steps
                    != case.get("manual_steps", [])
                ):
                    raise PermissionError(
                        "Approved test case content mismatch."
                    )

                from database.repositories.approval_repository import (
                    ApprovalRepository
                )

                reviewed_at = (
                    ApprovalRepository.parse_datetime(
                        case.get("reviewed_at")
                    )
                )

                if (
                    reviewed_at is None
                    or record.reviewed_at != reviewed_at
                    or record.reviewed_by
                    != case.get("reviewed_by")
                    or record.review_comments
                    != case.get("review_comments")
                ):
                    raise PermissionError(
                        "Approval is outdated. "
                        "Export the latest review."
                    )

        return True