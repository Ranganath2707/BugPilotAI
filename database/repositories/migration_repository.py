import sqlite3
import json

from pathlib import Path
from datetime import datetime, timezone

from sqlalchemy import select

from database.postgres_connection import SessionLocal

from database.models import (
    Project,
    Defect,
    DefectHistory,
    Evidence,
    TestExecution,
    ExecutionResult
)


class MigrationRepository:

    def __init__(self, sqlite_path):

        self.sqlite_path = Path(sqlite_path)

        if not self.sqlite_path.is_file():
            raise FileNotFoundError(sqlite_path)

    def get_sqlite_connection(self):

        connection = sqlite3.connect(
            self.sqlite_path.resolve().as_uri() + "?mode=ro",
            uri=True
        )

        connection.row_factory = sqlite3.Row

        return connection

    @staticmethod
    def parse_datetime(value):

        if not value:
            return None

        result = datetime.fromisoformat(
            value.replace("Z", "+00:00")
        )

        if result.tzinfo is None:
            result = result.replace(tzinfo=timezone.utc)

        return result

    @staticmethod
    def parse_json(value):

        if not value:
            return {}

        try:
            return json.loads(value)

        except (ValueError, TypeError):
            return {}

    def find_execution_result(
        self, db, project_id, row
    ):

        draft = self.parse_json(
            row["original_draft_json"]
        )

        source = draft.get("source_execution_report")

        if not source:
            return None

        source = Path(source).resolve()

        executions = db.scalars(
            select(TestExecution).where(
                TestExecution.project_id == project_id
            )
        ).all()

        matches = []

        for execution in executions:

            report = execution.execution_data

            paths = [
                report.get("source_cli_report"),
                report.get("json_report")
            ]

            paths = [
                Path(path).resolve()
                for path in paths if path
            ]

            if source not in paths:
                continue

            result = db.scalar(
                select(ExecutionResult).where(
                    ExecutionResult.execution_id
                    == execution.id,
                    ExecutionResult.external_test_case_id
                    == row["test_case_id"]
                )
            )

            if result is not None:
                matches.append(result.id)

        if len(matches) == 1:
            return matches[0]

        return None

    def migrate(self, project_id):

        summary = {
            "defects_imported": 0,
            "history_imported": 0,
            "evidence_imported": 0,
            "duplicates_skipped": 0,
            "linked_defects": 0,
            "unlinked_defects": 0
        }

        connection = self.get_sqlite_connection()

        try:

            connection.execute("BEGIN")

            defects = connection.execute(
                "SELECT * FROM defects"
            ).fetchall()

            history = connection.execute(
                "SELECT * FROM defect_history "
                "ORDER BY changed_at, history_id"
            ).fetchall()

            evidence = connection.execute(
                "SELECT * FROM defect_evidence"
            ).fetchall()

            with SessionLocal.begin() as db:

                project = db.get(Project, project_id)

                if project is None:
                    raise ValueError("Project not found.")

                if project.website_url != (
                    "http://127.0.0.1:8000/registration.html"
                ):
                    raise ValueError(
                        "Registration project required."
                    )

                defect_mapping = {}

                # Migrate defects

                for row in defects:

                    existing = db.scalar(
                        select(Defect).where(
                            Defect.defect_id
                            == row["defect_id"]
                        )
                    )

                    if existing is not None:

                        if (
                            existing.project_id != project_id
                            or existing.source_failure_id
                            != row["source_failure_id"]
                        ):
                            raise ValueError(
                                "Existing defect mismatch."
                            )

                        defect_mapping[
                            row["defect_id"]
                        ] = existing.id

                        summary["duplicates_skipped"] += 1

                        continue

                    execution_result_id = (
                        self.find_execution_result(
                            db, project_id, row
                        )
                    )

                    original_data = dict(row)

                    original_data["parsed_original_draft"] = (
                        self.parse_json(
                            row["original_draft_json"]
                        )
                    )

                    defect = Defect(
                        defect_id=row["defect_id"],
                        source_failure_id=row[
                            "source_failure_id"
                        ],
                        project_id=project_id,
                        execution_result_id=execution_result_id,
                        external_test_case_id=row[
                            "test_case_id"
                        ],
                        title=row["title"],
                        description=row["description"],
                        severity=row["severity"],
                        priority=row["priority"],
                        issue_type=row["issue_type"],
                        status=row["status"],
                        assigned_to=row["assigned_to"],
                        reviewed_by=row["reviewed_by"],
                        review_comments=row[
                            "review_comments"
                        ],
                        defect_data=original_data,
                        created_at=self.parse_datetime(
                            row["created_at"]
                        ),
                        updated_at=self.parse_datetime(
                            row["updated_at"]
                        )
                    )

                    db.add(defect)
                    db.flush()

                    defect_mapping[
                        row["defect_id"]
                    ] = defect.id

                    summary["defects_imported"] += 1

                    if execution_result_id is not None:
                        summary["linked_defects"] += 1
                    else:
                        summary["unlinked_defects"] += 1

                # Migrate defect history

                for row in history:

                    postgres_defect_id = defect_mapping[
                        row["defect_id"]
                    ]

                    changed_at = self.parse_datetime(
                        row["changed_at"]
                    )

                    existing = db.scalar(
                        select(DefectHistory.id).where(
                            DefectHistory.defect_id
                            == postgres_defect_id,
                            DefectHistory.old_status
                            == row["old_status"],
                            DefectHistory.new_status
                            == row["new_status"],
                            DefectHistory.action
                            == row["action"],
                            DefectHistory.changed_by
                            == row["changed_by"],
                            DefectHistory.comments
                            == row["comments"],
                            DefectHistory.changed_at
                            == changed_at
                        ).limit(1)
                    )

                    if existing is not None:

                        summary["duplicates_skipped"] += 1

                        continue

                    history_record = DefectHistory(
                        defect_id=postgres_defect_id,
                        old_status=row["old_status"],
                        new_status=row["new_status"],
                        action=row["action"],
                        changed_by=row["changed_by"],
                        comments=row["comments"],
                        changed_at=changed_at
                    )

                    db.add(history_record)
                    db.flush()

                    summary["history_imported"] += 1

                # Migrate screenshot evidence

                for row in evidence:

                    postgres_defect_id = defect_mapping[
                        row["defect_id"]
                    ]

                    existing = db.scalar(
                        select(Evidence).where(
                            Evidence.evidence_id
                            == row["evidence_id"]
                        )
                    )

                    if existing is not None:

                        if existing.defect_id != postgres_defect_id:
                            raise ValueError(
                                "Evidence ownership mismatch."
                            )

                        summary["duplicates_skipped"] += 1

                        continue

                    parent = db.get(
                        Defect, postgres_defect_id
                    )

                    evidence_record = Evidence(
                        evidence_id=row["evidence_id"],
                        defect_id=postgres_defect_id,
                        execution_result_id=(
                            parent.execution_result_id
                        ),
                        file_path=row["file_path"],
                        file_format=row["file_format"],
                        file_size_bytes=row[
                            "file_size_bytes"
                        ],
                        width=row["width"],
                        height=row["height"],
                        sha256=row["sha256"],
                        evidence_status=row[
                            "evidence_status"
                        ],
                        integrity_verified=bool(
                            row["integrity_verified"]
                        ),
                        created_at=self.parse_datetime(
                            row["created_at"]
                        )
                    )

                    db.add(evidence_record)

                    summary["evidence_imported"] += 1

            return summary

        finally:

            connection.close()