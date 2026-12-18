from datetime import datetime, timezone

from sqlalchemy import select

from database.postgres_connection import SessionLocal

from database.models import (
    TestCase,
    TestScenario,
    WebsiteScan
)


class ApprovalRepository:

    @staticmethod
    def parse_datetime(value):

        if not value:
            return None

        result = datetime.fromisoformat(
            value.replace("Z", "+00:00")
        )

        if result.tzinfo is None:
            result = result.replace(
                tzinfo=timezone.utc
            )

        return result

    def synchronize_review(
        self,
        review_report,
        project_id
    ):

        generation_id = review_report.get(
            "generation_id"
        )

        review_id = review_report.get(
            "review_id"
        )

        cases = review_report.get(
            "test_cases", []
        )

        if not generation_id or not review_id or not cases:
            raise ValueError(
                "Invalid review report."
            )

        case_ids = [
            case["test_case_id"]
            for case in cases
        ]

        if len(case_ids) != len(set(case_ids)):
            raise ValueError(
                "Duplicate test case IDs."
            )

        summary = {
            "total_test_cases": len(cases),
            "approved": 0,
            "rejected": 0,
            "pending": 0,
            "updated": 0,
            "unchanged": 0
        }

        with SessionLocal.begin() as db:

            for case in cases:

                status = case.get(
                    "approval_status", "PENDING"
                )

                if status not in [
                    "APPROVED",
                    "REJECTED",
                    "PENDING"
                ]:
                    raise ValueError(
                        "Invalid approval status."
                    )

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
                    .with_for_update(of=TestCase)
                )

                if record is None:
                    raise ValueError(
                        "Test case not found: "
                        + case["test_case_id"]
                    )

                # Verify reviewed content matches
                # the stored test case.

                if (
                    record.automation_steps
                    != case.get("steps", [])
                    or record.expected_result
                    != case.get("expected_result")
                    or record.manual_steps
                    != case.get("manual_steps", [])
                    or record.test_data
                    != case.get("test_data", {})
                ):
                    raise ValueError(
                        "Test case content mismatch: "
                        + case["test_case_id"]
                    )

                reviewer = case.get("reviewed_by")
                comments = case.get("review_comments")

                reviewed_at = self.parse_datetime(
                    case.get("reviewed_at")
                )

                if status != "PENDING":

                    if not reviewer or not reviewed_at:
                        raise ValueError(
                            "Missing human review details."
                        )

                summary[status.lower()] += 1

                if (
                    record.approval_status == status
                    and record.reviewed_by == reviewer
                    and record.review_comments == comments
                    and record.reviewed_at == reviewed_at
                ):

                    summary["unchanged"] += 1
                    continue

                if record.approval_status != "PENDING":

                    if (
                        reviewed_at is None
                        or record.reviewed_at is None
                        or reviewed_at <= record.reviewed_at
                    ):
                        raise ValueError(
                            "Conflicting or outdated review."
                        )

                record.approval_status = status

                record.reviewed_by = reviewer

                record.review_comments = comments

                record.reviewed_at = reviewed_at

                summary["updated"] += 1

        return summary