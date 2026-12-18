from uuid import uuid4

import pytest

from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError

from database.models import (
    Project,
    TestExecution,
    ExecutionResult,
    Defect,
    DefectHistory,
    Evidence
)


# -----------------------------------
# PREPARE TEST DATA
# -----------------------------------

@pytest.fixture
def sample_data(test_session_factory):

    unique_id = uuid4().hex.upper()

    with test_session_factory.begin() as db:

        project = Project(
            project_name=f"Test Project {unique_id}",
            description="Automated integration testing",
            website_url="http://127.0.0.1:8000/registration.html",
            status="ACTIVE"
        )

        db.add(project)
        db.flush()

        execution = TestExecution(
            execution_id=f"EXEC_{unique_id}",
            project_id=project.id,
            status="COMPLETED",
            total_test_cases=1,
            passed=0,
            failed=1,
            errors=0,
            pass_percentage=0,
            duration_seconds=1.0,
            execution_data={}
        )

        db.add(execution)
        db.flush()

        result = ExecutionResult(
            execution_id=execution.id,
            external_test_case_id="TC_TEST_001",
            scenario="Validate registration",
            expected_result="Registration successful",
            actual_result="Registration failed",
            status="FAIL",
            duration_seconds=1.0,
            result_data={}
        )

        db.add(result)
        db.flush()

        project_id = project.id
        execution_id = execution.execution_id

    defect = {
        "defect_id": "DEF_" + uuid4().hex[:12].upper(),
        "source_failure_id": (
            "FAIL_" + uuid4().hex[:12].upper()
        ),
        "test_case_id": "TC_TEST_001",
        "title": "Synthetic registration defect",
        "description": "Defect created for automated testing",
        "severity": "Major",
        "priority": "High",
        "issue_type": "POTENTIAL_APPLICATION_DEFECT",
        "expected_result": "Registration successful",
        "actual_result": "Registration failed",
        "evidence": {
            "evidence_id": (
                "EVD_" + uuid4().hex[:12].upper()
            ),
            "evidence_status": "MISSING",
            "integrity_verified": False,
            "metadata": {}
        }
    }

    return {
        "project_id": project_id,
        "execution_id": execution_id,
        "source_report_id": "EVR_" + unique_id,
        "defect": defect
    }


# -----------------------------------
# HELPER FUNCTIONS
# -----------------------------------

def import_sample(repository, sample_data):

    return repository.import_defect(
        project_id=sample_data["project_id"],
        defect=sample_data["defect"],
        source_report_id=sample_data["source_report_id"],
        execution_id=sample_data["execution_id"]
    )


@pytest.fixture
def imported_defect(defect_repository, sample_data):

    result = import_sample(
        defect_repository,
        sample_data
    )

    assert result["status"] == "IMPORTED"

    return result["defect_id"]


def approve_and_assign(repository, defect_id):

    repository.review_defect(
        defect_id,
        "APPROVE",
        "Test Reviewer",
        "Synthetic defect confirmed"
    )

    repository.assign_defect(
        defect_id,
        "Test Developer",
        "Test Manager"
    )


def move_to_retest(repository, defect_id):

    approve_and_assign(repository, defect_id)

    for status in ["IN_PROGRESS", "FIXED", "RETEST"]:

        repository.update_status(
            defect_id,
            status,
            "Test User",
            f"Moving to {status}"
        )


# -----------------------------------
# TC_DB_001 - DEFECT INSERTION
# -----------------------------------

def test_insert_defect(
    defect_repository,
    sample_data
):

    result = import_sample(
        defect_repository,
        sample_data
    )

    assert result["status"] == "IMPORTED"

    defect = defect_repository.get_defect(
        result["defect_id"]
    )

    assert defect["status"] == "PENDING_REVIEW"
    assert defect["project_id"] == sample_data["project_id"]


# -----------------------------------
# TC_DB_002 - DUPLICATE PREVENTION
# -----------------------------------

def test_duplicate_defect(
    defect_repository,
    sample_data
):

    first = import_sample(
        defect_repository,
        sample_data
    )

    second = import_sample(
        defect_repository,
        sample_data
    )

    assert first["status"] == "IMPORTED"
    assert second["status"] == "DUPLICATE"

    assert first["defect_id"] == second["defect_id"]

    records = defect_repository.list_defects(
        project_id=sample_data["project_id"]
    )

    assert len(records) == 1

    assert len(
        defect_repository.get_history(first["defect_id"])
    ) == 1

    assert len(
        defect_repository.get_evidence(first["defect_id"])
    ) == 1


# -----------------------------------
# TC_DB_003 - APPROVE DEFECT
# -----------------------------------

def test_approve_defect(
    defect_repository,
    imported_defect
):

    status = defect_repository.review_defect(
        imported_defect,
        "APPROVE",
        "Test Reviewer",
        "Application defect confirmed"
    )

    assert status == "NEW"

    defect = defect_repository.get_defect(
        imported_defect
    )

    assert defect["status"] == "NEW"
    assert defect["reviewed_by"] == "Test Reviewer"


# -----------------------------------
# TC_DB_004 - REJECT DEFECT
# -----------------------------------

def test_reject_defect(
    defect_repository,
    imported_defect
):

    status = defect_repository.review_defect(
        imported_defect,
        "REJECT",
        "Test Reviewer",
        "Not a valid application defect"
    )

    assert status == "REJECTED"

    assert defect_repository.get_defect(
        imported_defect
    )["status"] == "REJECTED"


# -----------------------------------
# TC_DB_005 - INVALID APPROVAL
# -----------------------------------

def test_reject_invalid_approval(
    defect_repository,
    sample_data
):

    sample_data["defect"]["issue_type"] = (
        "AUTOMATION_ISSUE"
    )

    result = import_sample(
        defect_repository,
        sample_data
    )

    defect_id = result["defect_id"]

    with pytest.raises(ValueError):

        defect_repository.review_defect(
            defect_id,
            "APPROVE",
            "Test Reviewer",
            "Invalid approval attempt"
        )

    assert defect_repository.get_defect(
        defect_id
    )["status"] == "PENDING_REVIEW"


# -----------------------------------
# TC_DB_006 - ASSIGN DEVELOPER
# -----------------------------------

def test_assign_developer(
    defect_repository,
    imported_defect
):

    approve_and_assign(
        defect_repository,
        imported_defect
    )

    defect = defect_repository.get_defect(
        imported_defect
    )

    assert defect["status"] == "ASSIGNED"
    assert defect["assigned_to"] == "Test Developer"


# -----------------------------------
# TC_DB_007 - START FIXING
# -----------------------------------

def test_start_fixing(
    defect_repository,
    imported_defect
):

    approve_and_assign(
        defect_repository,
        imported_defect
    )

    status = defect_repository.update_status(
        imported_defect,
        "IN_PROGRESS",
        "Test Developer",
        "Started fixing"
    )

    assert status == "IN_PROGRESS"


# -----------------------------------
# TC_DB_008 - COMPLETE FIX
# -----------------------------------

def test_complete_fix(
    defect_repository,
    imported_defect
):

    approve_and_assign(
        defect_repository,
        imported_defect
    )

    defect_repository.update_status(
        imported_defect,
        "IN_PROGRESS",
        "Test Developer",
        "Started fixing"
    )

    status = defect_repository.update_status(
        imported_defect,
        "FIXED",
        "Test Developer",
        "Fix completed"
    )

    assert status == "FIXED"


# -----------------------------------
# TC_DB_009 - RETEST DEFECT
# -----------------------------------

def test_retest_defect(
    defect_repository,
    imported_defect
):

    move_to_retest(
        defect_repository,
        imported_defect
    )

    defect = defect_repository.get_defect(
        imported_defect
    )

    assert defect["status"] == "RETEST"


# -----------------------------------
# TC_DB_010 - REOPEN DEFECT
# -----------------------------------

def test_reopen_defect(
    defect_repository,
    imported_defect
):

    move_to_retest(
        defect_repository,
        imported_defect
    )

    status = defect_repository.update_status(
        imported_defect,
        "REOPENED",
        "Test Tester",
        "Defect still exists"
    )

    assert status == "REOPENED"


# -----------------------------------
# TC_DB_011 - CLOSE DEFECT
# -----------------------------------

def test_close_defect(
    defect_repository,
    imported_defect
):

    move_to_retest(
        defect_repository,
        imported_defect
    )

    status = defect_repository.update_status(
        imported_defect,
        "CLOSED",
        "Test Tester",
        "Retesting successful"
    )

    assert status == "CLOSED"

    assert defect_repository.get_defect(
        imported_defect
    )["status"] == "CLOSED"


# -----------------------------------
# TC_DB_012 - INVALID TRANSITION
# -----------------------------------

def test_invalid_transition(
    defect_repository,
    imported_defect
):

    with pytest.raises(ValueError):

        defect_repository.update_status(
            imported_defect,
            "CLOSED",
            "Test User",
            "Invalid transition"
        )

    assert defect_repository.get_defect(
        imported_defect
    )["status"] == "PENDING_REVIEW"


# -----------------------------------
# TC_DB_013 - AUDIT HISTORY
# -----------------------------------

def test_audit_history(
    defect_repository,
    imported_defect
):

    move_to_retest(
        defect_repository,
        imported_defect
    )

    defect_repository.update_status(
        imported_defect,
        "CLOSED",
        "Test Tester",
        "Retesting successful"
    )

    history = defect_repository.get_history(
        imported_defect
    )

    expected_statuses = [
        "PENDING_REVIEW",
        "NEW",
        "ASSIGNED",
        "IN_PROGRESS",
        "FIXED",
        "RETEST",
        "CLOSED"
    ]

    actual_statuses = [
        record["new_status"]
        for record in history
    ]

    assert actual_statuses == expected_statuses

    assert history[0]["action"] == "IMPORTED"
    assert history[1]["action"] == "HUMAN_REVIEW"
    assert history[2]["action"] == "ASSIGNMENT"


# -----------------------------------
# TC_DB_014 - EVIDENCE STORAGE
# -----------------------------------

def test_evidence_storage(
    defect_repository,
    imported_defect,
    sample_data
):

    evidence = defect_repository.get_evidence(
        imported_defect
    )

    assert len(evidence) == 1

    assert evidence[0]["evidence_id"] == (
        sample_data["defect"]["evidence"]["evidence_id"]
    )

    assert evidence[0]["evidence_status"] == "MISSING"

    assert evidence[0]["integrity_verified"] is False


# -----------------------------------
# TC_DB_015 - TRANSACTION ROLLBACK
# -----------------------------------

def test_transaction_rollback(
    defect_repository,
    sample_data,
    test_session_factory
):

    first = import_sample(
        defect_repository,
        sample_data
    )

    assert first["status"] == "IMPORTED"

    def get_counts():

        with test_session_factory() as db:

            return {
                "defects": db.scalar(
                    select(func.count(Defect.id))
                ),
                "history": db.scalar(
                    select(func.count(DefectHistory.id))
                ),
                "evidence": db.scalar(
                    select(func.count(Evidence.id))
                )
            }

    before = get_counts()

    # Create a new defect identity while retaining
    # the existing evidence ID to force a UNIQUE
    # constraint violation.

    sample_data["defect"]["defect_id"] = (
        "DEF_" + uuid4().hex[:12].upper()
    )

    sample_data["defect"]["source_failure_id"] = (
        "FAIL_" + uuid4().hex[:12].upper()
    )

    failed_defect_id = sample_data["defect"]["defect_id"]

    with pytest.raises(IntegrityError):

        import_sample(
            defect_repository,
            sample_data
        )

    after = get_counts()

    assert before == after

    with pytest.raises(ValueError):

        defect_repository.get_defect(
            failed_defect_id
        )