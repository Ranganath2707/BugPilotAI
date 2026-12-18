import re

from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import select, func, or_
from sqlalchemy.exc import IntegrityError

from database.postgres_connection import SessionLocal

from database.models import (
    Project,
    Defect,
    DefectHistory,
    Evidence,
    TestExecution,
    ExecutionResult
)


class DefectRepository:

    # -----------------------------------
    # SERIALIZE DATABASE RECORD
    # -----------------------------------

    @staticmethod
    def serialize(record):

        data = {}

        for column in record.__table__.columns:

            value = getattr(record, column.name)

            if hasattr(value, "isoformat"):
                value = value.isoformat()

            data[column.name] = value

        return data

    # -----------------------------------
    # ADD DEFECT HISTORY
    # -----------------------------------

    def add_history(
        self,
        db,
        defect_id,
        old_status,
        new_status,
        action,
        changed_by,
        comments=""
    ):

        history = DefectHistory(
            defect_id=defect_id,
            old_status=old_status,
            new_status=new_status,
            action=action,
            changed_by=changed_by,
            comments=comments,
            changed_at=datetime.now(timezone.utc)
        )

        db.add(history)

    # -----------------------------------
    # IMPORT SINGLE DEFECT
    # -----------------------------------

    def import_defect(
        self,
        project_id,
        defect,
        source_report_id,
        execution_id=None
    ):

        if not isinstance(defect, dict):
            raise ValueError("Invalid defect record.")

        required_fields = [
            "defect_id",
            "source_failure_id",
            "test_case_id",
            "title",
            "description",
            "severity",
            "priority",
            "issue_type"
        ]

        for field in required_fields:

            value = defect.get(field)

            if not isinstance(value, str) or not value.strip():

                raise ValueError(
                    f"Missing or invalid required field: {field}"
                )

        if not re.fullmatch(
            r"DEF_[A-F0-9]{12}",
            defect["defect_id"]
        ):

            raise ValueError("Invalid defect ID.")

        with SessionLocal.begin() as db:

            # Validate project

            project = db.get(Project, project_id)

            if project is None:

                raise ValueError("Project not found.")

            if project.status != "ACTIVE":

                raise ValueError("Project is not active.")

            # Duplicate prevention

            existing = db.scalars(
                select(Defect).where(
                    or_(
                        Defect.defect_id
                        == defect["defect_id"],

                        Defect.source_failure_id
                        == defect["source_failure_id"]
                    )
                )
            ).all()

            if existing:

                if len(existing) != 1:

                    raise ValueError(
                        "Conflicting defect identifiers."
                    )

                record = existing[0]

                if record.project_id != project_id:

                    raise ValueError(
                        "Defect belongs to another project."
                    )

                if (
                    record.source_failure_id
                    != defect["source_failure_id"]
                    or record.external_test_case_id
                    != defect["test_case_id"]
                ):

                    raise ValueError(
                        "Defect identity mismatch."
                    )

                return {
                    "status": "DUPLICATE",
                    "defect_id": record.defect_id
                }

            # Validate execution

            if not execution_id:

                raise ValueError(
                    "Execution ID is required for new defects."
                )

            execution = db.scalar(
                select(TestExecution).where(
                    TestExecution.execution_id
                    == execution_id,

                    TestExecution.project_id
                    == project_id
                )
            )

            if execution is None:

                raise ValueError(
                    "Execution not found for this project."
                )

            # Validate execution result

            execution_result = db.scalar(
                select(ExecutionResult).where(
                    ExecutionResult.execution_id
                    == execution.id,

                    ExecutionResult.external_test_case_id
                    == defect["test_case_id"]
                )
            )

            if execution_result is None:

                raise ValueError(
                    "Execution result not found."
                )

            if execution_result.status not in [
                "FAIL",
                "ERROR"
            ]:

                raise ValueError(
                    "Defects require a failed or "
                    "errored execution result."
                )

            # Preserve original defect information

            defect_data = {
                **defect,
                "source_report_id": source_report_id,
                "source_execution_id": execution_id
            }

            # Create defect record

            record = Defect(
                defect_id=defect["defect_id"],
                source_failure_id=defect["source_failure_id"],
                project_id=project_id,
                execution_result_id=execution_result.id,
                external_test_case_id=defect["test_case_id"],
                title=defect["title"],
                description=defect["description"],
                severity=defect["severity"],
                priority=defect["priority"],
                issue_type=defect["issue_type"],
                status="PENDING_REVIEW",
                defect_data=defect_data
            )

            db.add(record)

            db.flush()

            # Store evidence metadata

            evidence = defect.get("evidence") or {}

            if evidence:

                if not isinstance(evidence, dict):

                    raise ValueError(
                        "Invalid evidence information."
                    )

                metadata = evidence.get("metadata") or {}

                if not isinstance(metadata, dict):

                    raise ValueError(
                        "Invalid evidence metadata."
                    )

                evidence_record = Evidence(
                    evidence_id=(
                        evidence.get("evidence_id")
                        or "EVD_" + uuid4().hex.upper()
                    ),
                    defect_id=record.id,
                    execution_result_id=execution_result.id,
                    file_path=evidence.get("stored_path"),
                    file_format=metadata.get("file_format"),
                    file_size_bytes=metadata.get(
                        "file_size_bytes"
                    ),
                    width=metadata.get("width"),
                    height=metadata.get("height"),
                    sha256=metadata.get("sha256"),
                    evidence_status=evidence.get(
                        "evidence_status",
                        "MISSING"
                    ),
                    integrity_verified=(
                        evidence.get("integrity_verified")
                        is True
                    )
                )

                db.add(evidence_record)

            # Create initial audit history

            self.add_history(
                db=db,
                defect_id=record.id,
                old_status=None,
                new_status="PENDING_REVIEW",
                action="IMPORTED",
                changed_by="SYSTEM",
                comments="AI-generated issue draft imported"
            )

            db.flush()

            return {
                "status": "IMPORTED",
                "defect_id": record.defect_id,
                "project_id": project_id,
                "execution_result_id": execution_result.id
            }

    # -----------------------------------
    # IMPORT COMPLETE EVIDENCE REPORT
    # -----------------------------------

    def import_report(self, project_id, report):

        if not isinstance(report, dict):

            raise ValueError("Invalid evidence report.")

        source_report_id = report.get(
            "evidence_report_id"
        )

        execution_id = report.get(
            "source_execution_id"
        )

        defects = report.get("defects")

        if not source_report_id:

            raise ValueError(
                "Missing evidence report ID."
            )

        if not isinstance(defects, list) or not defects:

            raise ValueError(
                "Invalid or empty defect report."
            )

        summary = {
            "project_id": project_id,
            "evidence_report_id": source_report_id,
            "total_drafts": len(defects),
            "imported": 0,
            "duplicates": 0,
            "errors": 0,
            "error_details": []
        }

        for defect in defects:

            defect_id = (
                defect.get("defect_id")
                if isinstance(defect, dict)
                else None
            )

            try:

                result = self.import_defect(
                    project_id=project_id,
                    defect=defect,
                    source_report_id=source_report_id,
                    execution_id=execution_id
                )

                if result["status"] == "IMPORTED":

                    summary["imported"] += 1

                elif result["status"] == "DUPLICATE":

                    summary["duplicates"] += 1

            except IntegrityError:

                summary["errors"] += 1

                summary["error_details"].append({
                    "defect_id": defect_id,
                    "error": "Database constraint violation."
                })

            except Exception as error:

                summary["errors"] += 1

                summary["error_details"].append({
                    "defect_id": defect_id,
                    "error": str(error)
                })

        return summary

    # -----------------------------------
    # RETRIEVE ALL DEFECTS
    # -----------------------------------

    def list_defects(
        self,
        status=None,
        severity=None,
        priority=None,
        search=None,
        project_id=None
    ):

        with SessionLocal() as db:

            query = select(Defect)

            if project_id is not None:

                query = query.where(
                    Defect.project_id == project_id
                )

            if status:

                query = query.where(
                    Defect.status == status.upper()
                )

            if severity:

                query = query.where(
                    func.lower(Defect.severity)
                    == severity.lower()
                )

            if priority:

                query = query.where(
                    func.lower(Defect.priority)
                    == priority.lower()
                )

            if search:

                query = query.where(
                    or_(
                        Defect.title.icontains(
                            search,
                            autoescape=True
                        ),
                        Defect.description.icontains(
                            search,
                            autoescape=True
                        ),
                        Defect.defect_id.icontains(
                            search,
                            autoescape=True
                        ),
                        Defect.external_test_case_id.icontains(
                            search,
                            autoescape=True
                        )
                    )
                )

            query = query.order_by(
                Defect.created_at.desc(),
                Defect.id.desc()
            )

            records = db.scalars(query).all()

            return [
                self.serialize(record)
                for record in records
            ]

    # -----------------------------------
    # RETRIEVE SINGLE DEFECT
    # -----------------------------------

    def get_defect(self, defect_id):

        with SessionLocal() as db:

            record = db.scalar(
                select(Defect).where(
                    Defect.defect_id == defect_id
                )
            )

            if record is None:

                raise ValueError(
                    f"Defect not found: {defect_id}"
                )

            return self.serialize(record)

    # -----------------------------------
    # DEFECT HISTORY
    # -----------------------------------

    def get_history(self, defect_id):

        with SessionLocal() as db:

            defect = db.scalar(
                select(Defect).where(
                    Defect.defect_id == defect_id
                )
            )

            if defect is None:

                raise ValueError(
                    f"Defect not found: {defect_id}"
                )

            records = db.scalars(
                select(DefectHistory)
                .where(
                    DefectHistory.defect_id == defect.id
                )
                .order_by(
                    DefectHistory.changed_at.asc(),
                    DefectHistory.id.asc()
                )
            ).all()

            return [
                self.serialize(record)
                for record in records
            ]

    # -----------------------------------
    # DEFECT EVIDENCE
    # -----------------------------------

    def get_evidence(self, defect_id):

        with SessionLocal() as db:

            defect = db.scalar(
                select(Defect).where(
                    Defect.defect_id == defect_id
                )
            )

            if defect is None:

                raise ValueError(
                    f"Defect not found: {defect_id}"
                )

            records = db.scalars(
                select(Evidence)
                .where(
                    Evidence.defect_id == defect.id
                )
                .order_by(
                    Evidence.created_at.desc(),
                    Evidence.id.desc()
                )
            ).all()

            return [
                self.serialize(record)
                for record in records
            ]

    # -----------------------------------
    # COMPLETE DEFECT DETAILS
    # -----------------------------------

    def get_defect_details(self, defect_id):

        defect = self.get_defect(defect_id)

        defect["history"] = self.get_history(
            defect_id
        )

        defect["evidence"] = self.get_evidence(
            defect_id
        )

        return defect

    # -----------------------------------
    # DEFECT STATISTICS
    # -----------------------------------

    def get_statistics(self, project_id=None):

        with SessionLocal() as db:

            def distribution(column):

                query = select(
                    column,
                    func.count(Defect.id)
                )

                if project_id is not None:

                    query = query.where(
                        Defect.project_id == project_id
                    )

                query = query.group_by(column)

                rows = db.execute(query).all()

                return {
                    str(value): count
                    for value, count in rows
                }

            query = select(
                func.count(Defect.id)
            )

            if project_id is not None:

                query = query.where(
                    Defect.project_id == project_id
                )

            total = db.scalar(query)

            return {
                "total_defects": total,

                "status_distribution": distribution(
                    Defect.status
                ),

                "severity_distribution": distribution(
                    Defect.severity
                ),

                "priority_distribution": distribution(
                    Defect.priority
                ),

                "issue_type_distribution": distribution(
                    Defect.issue_type
                )
            }
    def review_defect(
        self,
        defect_id,
        decision,
        reviewer,
        comments
    ):

        decision = decision.strip().upper()
        reviewer = reviewer.strip()
        comments = comments.strip()

        if decision not in ["APPROVE", "REJECT"]:
            raise ValueError("Invalid review decision.")

        if not reviewer or not comments:
            raise ValueError(
                "Reviewer and comments are required."
            )

        with SessionLocal.begin() as db:

            defect = db.scalar(
                select(Defect)
                .where(Defect.defect_id == defect_id)
                .with_for_update()
            )

            if defect is None:
                raise ValueError(
                    f"Defect not found: {defect_id}"
                )

            if defect.status != "PENDING_REVIEW":
                raise ValueError(
                    "Defect has already been reviewed."
                )

            if decision == "APPROVE":

                if defect.issue_type != "POTENTIAL_APPLICATION_DEFECT":
                    raise ValueError(
                        "Non-application issues cannot be approved."
                    )

                new_status = "NEW"

            else:

                new_status = "REJECTED"

            now = datetime.now(timezone.utc)

            defect.status = new_status
            defect.reviewed_by = reviewer
            defect.review_comments = comments
            defect.updated_at = now

            defect.defect_data = {
                **defect.defect_data,
                "reviewed_at": now.isoformat()
            }

            self.add_history(
                db=db,
                defect_id=defect.id,
                old_status="PENDING_REVIEW",
                new_status=new_status,
                action="HUMAN_REVIEW",
                changed_by=reviewer,
                comments=comments
            )

            return new_status
    def assign_defect(
        self,
        defect_id,
        developer,
        changed_by
    ):

        developer = developer.strip()
        changed_by = changed_by.strip()

        if not developer or not changed_by:
            raise ValueError(
                "Developer and actor are required."
            )

        with SessionLocal.begin() as db:

            defect = db.scalar(
                select(Defect)
                .where(Defect.defect_id == defect_id)
                .with_for_update()
            )

            if defect is None:
                raise ValueError(
                    f"Defect not found: {defect_id}"
                )

            if defect.status not in ["NEW", "REOPENED"]:
                raise ValueError(
                    "Defect cannot be assigned."
                )

            old_status = defect.status

            defect.assigned_to = developer
            defect.status = "ASSIGNED"
            defect.updated_at = datetime.now(timezone.utc)

            self.add_history(
                db=db,
                defect_id=defect.id,
                old_status=old_status,
                new_status="ASSIGNED",
                action="ASSIGNMENT",
                changed_by=changed_by,
                comments=f"Assigned to {developer}"
            )

            return "ASSIGNED"
    def update_status(
        self,
        defect_id,
        new_status,
        changed_by,
        comments
    ):

        transitions = {
            "ASSIGNED": ["IN_PROGRESS"],
            "IN_PROGRESS": ["FIXED"],
            "FIXED": ["RETEST"],
            "RETEST": ["CLOSED", "REOPENED"],
            "REOPENED": ["IN_PROGRESS"]
        }

        new_status = new_status.strip().upper()
        changed_by = changed_by.strip()
        comments = comments.strip()

        if not changed_by or not comments:
            raise ValueError(
                "Actor and comments are required."
            )

        with SessionLocal.begin() as db:

            defect = db.scalar(
                select(Defect)
                .where(Defect.defect_id == defect_id)
                .with_for_update()
            )

            if defect is None:
                raise ValueError(
                    f"Defect not found: {defect_id}"
                )

            old_status = defect.status

            if new_status not in transitions.get(
                old_status, []
            ):
                raise ValueError(
                    f"Invalid transition: "
                    f"{old_status} to {new_status}"
                )

            defect.status = new_status
            defect.updated_at = datetime.now(timezone.utc)

            self.add_history(
                db=db,
                defect_id=defect.id,
                old_status=old_status,
                new_status=new_status,
                action="STATUS_UPDATE",
                changed_by=changed_by,
                comments=comments
            )

            return new_status