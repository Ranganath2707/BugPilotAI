import pytest

from database.db_manager import DatabaseManager
from defect_engine.defect_repository import DefectRepository


@pytest.fixture
def repository(tmp_path):

    repo = DefectRepository()

    repo.db = DatabaseManager(
        tmp_path / "test_bugpilot.db"
    )

    repo.db.initialize_database()

    defect = {
        "defect_id": "DEF_TEST_001",
        "source_failure_id": "FAIL_TEST_001",
        "test_case_id": "TC_TEST_001",
        "title": "Synthetic registration validation defect",
        "module": "Registration",
        "description": "Demonstration record for lifecycle testing",
        "expected_result": "Invalid age should be rejected",
        "actual_result": "Invalid age accepted in simulated result",
        "severity": "Major",
        "priority": "High",
        "issue_type": "POTENTIAL_APPLICATION_DEFECT",
        "failure_category": "ASSERTION_FAILURE",
        "preconditions": [],
        "steps_to_reproduce": []
    }

    repo.import_defect(defect, "TEST_REPORT_001")

    return repo


def test_defect_approval(repository):

    status = repository.review_defect(
        "DEF_TEST_001",
        "APPROVE",
        "Test Reviewer",
        "Synthetic defect verified for lifecycle testing"
    )

    assert status == "NEW"


def test_defect_rejection(repository):

    status = repository.review_defect(
        "DEF_TEST_001",
        "REJECT",
        "Test Reviewer",
        "Synthetic rejection test"
    )

    assert status == "REJECTED"


def test_rejected_defect_assignment(repository):

    repository.review_defect(
        "DEF_TEST_001",
        "REJECT",
        "Test Reviewer",
        "Reject demonstration defect"
    )

    with pytest.raises(ValueError):

        repository.assign_defect(
            "DEF_TEST_001",
            "Developer1",
            "Test Reviewer"
        )


def test_invalid_status_transition(repository):

    with pytest.raises(ValueError):

        repository.update_status(
            "DEF_TEST_001",
            "CLOSED",
            "Test Reviewer",
            "Attempt direct closure"
        )


def test_complete_defect_lifecycle(repository):

    defect_id = "DEF_TEST_001"

    repository.review_defect(
        defect_id,
        "APPROVE",
        "Test Reviewer",
        "Synthetic defect approved"
    )

    status = repository.assign_defect(
        defect_id,
        "Developer1",
        "Test Reviewer"
    )

    assert status == "ASSIGNED"

    transitions = [
        ("IN_PROGRESS", "Development started"),
        ("FIXED", "Fix implemented"),
        ("RETEST", "Retesting started"),
        ("REOPENED", "Retesting failed"),
        ("IN_PROGRESS", "Fixing reopened defect"),
        ("FIXED", "Second fix implemented"),
        ("RETEST", "Second retest started"),
        ("CLOSED", "Retesting passed")
    ]

    for status, comments in transitions:

        result = repository.update_status(
            defect_id,
            status,
            "Test User",
            comments
        )

        assert result == status

    defect = repository.get_defect(defect_id)

    assert defect["status"] == "CLOSED"

    history = repository.get_history(defect_id)

    assert len(history) == 11


def test_duplicate_defect_import(repository):

    defect = repository.get_defect("DEF_TEST_001")

    result = repository.import_defect(
        defect,
        "TEST_REPORT_001"
    )

    assert result["status"] == "DUPLICATE"

    statistics = repository.get_statistics()

    assert statistics["total_defects"] == 1