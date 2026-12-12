import json

from datetime import datetime
from uuid import uuid4

from database.db_manager import DatabaseManager


class DefectRepository:

    def __init__(self):

        self.db = DatabaseManager()

    def current_time(self):

        return datetime.now().astimezone().isoformat()

    def add_history(
        self,
        connection,
        defect_id,
        old_status,
        new_status,
        action,
        changed_by,
        comments=""
    ):

        connection.execute("""
            INSERT INTO defect_history (
                defect_id,
                old_status,
                new_status,
                action,
                changed_by,
                comments,
                changed_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            defect_id,
            old_status,
            new_status,
            action,
            changed_by,
            comments,
            self.current_time()
        ))

    def import_defect(self, defect, source_report_id):

        now = self.current_time()

        with self.db.transaction() as connection:

            existing = connection.execute("""
                SELECT defect_id
                FROM defects
                WHERE defect_id = ?
                OR source_failure_id = ?
            """, (
                defect["defect_id"],
                defect["source_failure_id"]
            )).fetchone()

            if existing:

                return {
                    "status": "DUPLICATE",
                    "defect_id": existing["defect_id"]
                }

            record = {
                "defect_id": defect["defect_id"],
                "source_failure_id": defect["source_failure_id"],
                "test_case_id": defect["test_case_id"],
                "title": defect["title"],
                "module": defect.get("module"),
                "description": defect["description"],
                "expected_result": defect.get("expected_result"),
                "actual_result": defect.get("actual_result"),
                "severity": defect["severity"],
                "priority": defect["priority"],
                "issue_type": defect["issue_type"],
                "failure_category": defect.get("failure_category"),
                "possible_root_cause": defect.get(
                    "possible_root_cause"
                ),
                "recommendation": defect.get("recommendation"),
                "preconditions": json.dumps(
                    defect.get("preconditions", [])
                ),
                "steps_to_reproduce": json.dumps(
                    defect.get("steps_to_reproduce", [])
                ),
                "status": "PENDING_REVIEW",
                "source_report_id": source_report_id,
                "original_draft_json": json.dumps(
                    defect,
                    ensure_ascii=False
                ),
                "created_at": now,
                "updated_at": now
            }

            connection.execute("""
                INSERT INTO defects (
                    defect_id,
                    source_failure_id,
                    test_case_id,
                    title,
                    module,
                    description,
                    expected_result,
                    actual_result,
                    severity,
                    priority,
                    issue_type,
                    failure_category,
                    possible_root_cause,
                    recommendation,
                    preconditions,
                    steps_to_reproduce,
                    status,
                    source_report_id,
                    original_draft_json,
                    created_at,
                    updated_at
                )
                VALUES (
                    :defect_id,
                    :source_failure_id,
                    :test_case_id,
                    :title,
                    :module,
                    :description,
                    :expected_result,
                    :actual_result,
                    :severity,
                    :priority,
                    :issue_type,
                    :failure_category,
                    :possible_root_cause,
                    :recommendation,
                    :preconditions,
                    :steps_to_reproduce,
                    :status,
                    :source_report_id,
                    :original_draft_json,
                    :created_at,
                    :updated_at
                )
            """, record)

            evidence = defect.get("evidence") or {}

            if evidence:

                metadata = evidence.get("metadata") or {}

                connection.execute("""
                    INSERT INTO defect_evidence (
                        evidence_id,
                        defect_id,
                        file_path,
                        original_path,
                        file_format,
                        file_size_bytes,
                        width,
                        height,
                        sha256,
                        evidence_status,
                        integrity_verified,
                        created_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    evidence.get("evidence_id")
                    or "EVD_" + uuid4().hex.upper(),

                    defect["defect_id"],
                    evidence.get("stored_path"),
                    evidence.get("original_path"),
                    metadata.get("file_format"),
                    metadata.get("file_size_bytes"),
                    metadata.get("width"),
                    metadata.get("height"),
                    metadata.get("sha256"),
                    evidence.get("evidence_status", "MISSING"),
                    int(
                        evidence.get("integrity_verified", False)
                    ),
                    now
                ))

            self.add_history(
                connection=connection,
                defect_id=defect["defect_id"],
                old_status=None,
                new_status="PENDING_REVIEW",
                action="IMPORTED",
                changed_by="SYSTEM",
                comments="AI-generated issue draft imported"
            )

            return {
                "status": "IMPORTED",
                "defect_id": defect["defect_id"]
            }

    def get_defect(self, defect_id):

        with self.db.transaction() as connection:

            row = connection.execute("""
                SELECT *
                FROM defects
                WHERE defect_id = ?
            """, (defect_id,)).fetchone()

        return dict(row) if row else None

    def list_defects(
        self,
        status=None,
        severity=None,
        priority=None,
        search=None
    ):

        query = "SELECT * FROM defects WHERE 1 = 1"

        parameters = []

        if status:

            query += " AND status = ?"

            parameters.append(status)

        if severity:

            query += " AND severity = ?"

            parameters.append(severity)

        if priority:

            query += " AND priority = ?"

            parameters.append(priority)

        if search:

            query += """
                AND (
                    title LIKE ?
                    OR defect_id LIKE ?
                    OR test_case_id LIKE ?
                    OR description LIKE ?
                )
            """

            keyword = f"%{search}%"

            parameters.extend([keyword] * 4)

        query += " ORDER BY created_at DESC"

        with self.db.transaction() as connection:

            rows = connection.execute(
                query,
                parameters
            ).fetchall()

        return [dict(row) for row in rows]

    def get_history(self, defect_id):

        with self.db.transaction() as connection:

            rows = connection.execute("""
                SELECT *
                FROM defect_history
                WHERE defect_id = ?
                ORDER BY history_id
            """, (defect_id,)).fetchall()

        return [dict(row) for row in rows]

    def get_evidence(self, defect_id):

        with self.db.transaction() as connection:

            rows = connection.execute("""
                SELECT *
                FROM defect_evidence
                WHERE defect_id = ?
            """, (defect_id,)).fetchall()

        return [dict(row) for row in rows]

    def get_statistics(self):

        statistics = {}

        with self.db.transaction() as connection:

            statistics["total_defects"] = connection.execute("""
                SELECT COUNT(*) AS total
                FROM defects
            """).fetchone()["total"]

            for column in [
                "status",
                "severity",
                "priority",
                "issue_type"
            ]:

                rows = connection.execute(f"""
                    SELECT {column}, COUNT(*) AS total
                    FROM defects
                    GROUP BY {column}
                """).fetchall()

                statistics[f"{column}_distribution"] = {
                    row[column]: row["total"]
                    for row in rows
                }

        return statistics
    def review_defect(
        self, defect_id, decision, reviewer, comments
    ):

        decision = decision.upper()

        if decision not in ["APPROVE", "REJECT"]:
            raise ValueError("Invalid review decision")

        if not reviewer.strip() or not comments.strip():
            raise ValueError("Reviewer and comments are required")

        with self.db.transaction() as connection:

            connection.execute("BEGIN IMMEDIATE")

            defect = connection.execute(
                "SELECT * FROM defects WHERE defect_id = ?",
                (defect_id,)
            ).fetchone()

            if not defect:
                raise ValueError("Defect not found")

            if defect["status"] != "PENDING_REVIEW":
                raise ValueError("Defect has already been reviewed")

            if decision == "APPROVE":

                if defect["issue_type"] != "POTENTIAL_APPLICATION_DEFECT":
                    raise ValueError(
                        "Non-application issues cannot be approved"
                    )

                new_status = "NEW"

            else:
                new_status = "REJECTED"

            now = self.current_time()

            connection.execute("""
                UPDATE defects
                SET status = ?,
                    reviewed_by = ?,
                    review_comments = ?,
                    reviewed_at = ?,
                    updated_at = ?
                WHERE defect_id = ?
            """, (
                new_status,
                reviewer,
                comments,
                now,
                now,
                defect_id
            ))

            self.add_history(
                connection,
                defect_id,
                "PENDING_REVIEW",
                new_status,
                "HUMAN_REVIEW",
                reviewer,
                comments
            )

        return new_status

    def assign_defect(
        self, defect_id, developer, changed_by
    ):

        if not developer.strip() or not changed_by.strip():
            raise ValueError("Developer and actor are required")

        with self.db.transaction() as connection:

            connection.execute("BEGIN IMMEDIATE")

            defect = connection.execute(
                "SELECT * FROM defects WHERE defect_id = ?",
                (defect_id,)
            ).fetchone()

            if not defect:
                raise ValueError("Defect not found")

            if defect["status"] not in ["NEW", "REOPENED"]:
                raise ValueError("Defect cannot be assigned")

            connection.execute("""
                UPDATE defects
                SET assigned_to = ?,
                    status = 'ASSIGNED',
                    updated_at = ?
                WHERE defect_id = ?
            """, (
                developer,
                self.current_time(),
                defect_id
            ))

            self.add_history(
                connection,
                defect_id,
                defect["status"],
                "ASSIGNED",
                "ASSIGNMENT",
                changed_by,
                f"Assigned to {developer}"
            )

        return "ASSIGNED"

    def update_status(
        self, defect_id, new_status, changed_by, comments
    ):

        transitions = {
            "ASSIGNED": ["IN_PROGRESS"],
            "IN_PROGRESS": ["FIXED"],
            "FIXED": ["RETEST"],
            "RETEST": ["CLOSED", "REOPENED"],
            "REOPENED": ["IN_PROGRESS"]
        }

        new_status = new_status.upper()

        if not changed_by.strip() or not comments.strip():
            raise ValueError("Actor and comments are required")

        with self.db.transaction() as connection:

            connection.execute("BEGIN IMMEDIATE")

            defect = connection.execute(
                "SELECT * FROM defects WHERE defect_id = ?",
                (defect_id,)
            ).fetchone()

            if not defect:
                raise ValueError("Defect not found")

            old_status = defect["status"]

            if new_status not in transitions.get(old_status, []):
                raise ValueError(
                    f"Invalid transition: {old_status} to {new_status}"
                )

            connection.execute("""
                UPDATE defects
                SET status = ?,
                    updated_at = ?
                WHERE defect_id = ?
            """, (
                new_status,
                self.current_time(),
                defect_id
            ))

            self.add_history(
                connection,
                defect_id,
                old_status,
                new_status,
                "STATUS_UPDATE",
                changed_by,
                comments
            )

        return new_status

        return statistics