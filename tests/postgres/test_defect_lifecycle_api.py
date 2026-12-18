import pytest

from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.app.routers.defect import router
from backend.app.services.defect_service import DefectService


app = FastAPI()

app.include_router(
    router,
    prefix="/api/v1"
)

client = TestClient(app)

BASE_URL = "/api/v1/defects"


# ----------------------------------------
# IMPORT DEFECT THROUGH API
# ----------------------------------------

@pytest.fixture
def api_defect(
    defect_repository,
    sample_data,
    monkeypatch
):

    report = {
        "evidence_report_id": sample_data["source_report_id"],
        "source_execution_id": sample_data["execution_id"],
        "defects": [sample_data["defect"]]
    }

    def mock_evidence_report(self, evidence_report_id):

        assert evidence_report_id == report["evidence_report_id"]

        return {
            "success": True,
            "message": "Evidence report retrieved successfully.",
            "data": report,
            "report_file": "synthetic_evidence_report.json"
        }

    monkeypatch.setattr(
        DefectService,
        "get_evidence_report",
        mock_evidence_report
    )

    response = client.post(
        f"{BASE_URL}/import",
        json={
            "project_id": sample_data["project_id"],
            "evidence_report_id": sample_data["source_report_id"]
        }
    )

    assert response.status_code == 200, response.text
    assert response.json()["success"] is True, response.text

    result = response.json()["data"]["import_result"]

    assert result["imported"] == 1, result
    assert result["errors"] == 0, result

    return sample_data["defect"]["defect_id"]


# ----------------------------------------
# HELPER FUNCTIONS
# ----------------------------------------

def get_defect(defect_id):

    response = client.get(
        f"{BASE_URL}/{defect_id}"
    )

    assert response.status_code == 200, response.text

    return response.json()["data"]["defect"]


def approve_defect(defect_id):

    response = client.post(
        f"{BASE_URL}/{defect_id}/review",
        json={
            "decision": "APPROVE",
            "reviewer": "Test Reviewer",
            "comments": "Synthetic application defect confirmed"
        }
    )

    assert response.status_code == 200, response.text
    assert get_defect(defect_id)["status"] == "NEW"


def assign_defect(defect_id):

    response = client.post(
        f"{BASE_URL}/{defect_id}/assign",
        json={
            "developer": "Test Developer",
            "changed_by": "Test Manager"
        }
    )

    assert response.status_code == 200, response.text
    assert get_defect(defect_id)["status"] == "ASSIGNED"


def change_status(defect_id, status):

    response = client.patch(
        f"{BASE_URL}/{defect_id}/status",
        json={
            "new_status": status,
            "changed_by": "Test User",
            "comments": f"Moving defect to {status}"
        }
    )

    assert response.status_code == 200, response.text
    assert get_defect(defect_id)["status"] == status


def move_to_retest(defect_id):

    approve_defect(defect_id)
    assign_defect(defect_id)

    for status in [
        "IN_PROGRESS",
        "FIXED",
        "RETEST"
    ]:

        change_status(defect_id, status)


# ----------------------------------------
# TC_API_001 - SUCCESSFUL IMPORT
# ----------------------------------------

def test_successful_import(api_defect):

    defect = get_defect(api_defect)

    assert defect["status"] == "PENDING_REVIEW"
    assert defect["test_case_id"] == "TC_TEST_001"
    assert defect["execution_result_id"] is not None


# ----------------------------------------
# TC_API_002 - DUPLICATE IMPORT
# ----------------------------------------

def test_duplicate_import(api_defect, sample_data):

    response = client.post(
        f"{BASE_URL}/import",
        json={
            "project_id": sample_data["project_id"],
            "evidence_report_id": sample_data["source_report_id"]
        }
    )

    assert response.status_code == 200, response.text

    result = response.json()["data"]["import_result"]

    assert result["imported"] == 0
    assert result["duplicates"] == 1
    assert result["errors"] == 0

    assert len(get_defect(api_defect)["history"]) == 1


# ----------------------------------------
# TC_API_003 - APPROVAL
# ----------------------------------------

def test_successful_approval(api_defect):

    approve_defect(api_defect)

    defect = get_defect(api_defect)

    assert defect["reviewed_by"] == "Test Reviewer"


# ----------------------------------------
# TC_API_004 - REJECTION
# ----------------------------------------

def test_successful_rejection(api_defect):

    response = client.post(
        f"{BASE_URL}/{api_defect}/review",
        json={
            "decision": "REJECT",
            "reviewer": "Test Reviewer",
            "comments": "Issue not confirmed"
        }
    )

    assert response.status_code == 200, response.text
    assert get_defect(api_defect)["status"] == "REJECTED"


# ----------------------------------------
# TC_API_005 - ASSIGNMENT
# ----------------------------------------

def test_successful_assignment(api_defect):

    approve_defect(api_defect)
    assign_defect(api_defect)

    assert get_defect(api_defect)["assigned_to"] == (
        "Test Developer"
    )


# ----------------------------------------
# TC_API_006 - COMPLETE LIFECYCLE
# ----------------------------------------

def test_complete_lifecycle(api_defect):

    move_to_retest(api_defect)

    change_status(api_defect, "CLOSED")

    assert get_defect(api_defect)["status"] == "CLOSED"


# ----------------------------------------
# TC_API_007 - REOPEN DEFECT
# ----------------------------------------

def test_reopen_defect(api_defect):

    move_to_retest(api_defect)

    change_status(api_defect, "REOPENED")

    assert get_defect(api_defect)["status"] == "REOPENED"


# ----------------------------------------
# TC_API_008 - INVALID TRANSITION
# ----------------------------------------

def test_invalid_transition(api_defect):

    response = client.patch(
        f"{BASE_URL}/{api_defect}/status",
        json={
            "new_status": "CLOSED",
            "changed_by": "Test User",
            "comments": "Invalid transition test"
        }
    )

    assert response.status_code == 400, response.text

    assert get_defect(api_defect)["status"] == (
        "PENDING_REVIEW"
    )


# ----------------------------------------
# TC_API_009 - AUDIT HISTORY
# ----------------------------------------

def test_complete_audit_history(api_defect):

    move_to_retest(api_defect)

    change_status(api_defect, "CLOSED")

    response = client.get(
        f"{BASE_URL}/{api_defect}/history"
    )

    assert response.status_code == 200, response.text

    data = response.json()["data"]

    expected = [
        "PENDING_REVIEW",
        "NEW",
        "ASSIGNED",
        "IN_PROGRESS",
        "FIXED",
        "RETEST",
        "CLOSED"
    ]

    actual = [
        record["new_status"]
        for record in data["history"]
    ]

    assert actual == expected
    assert data["total_history_records"] == 7


# ----------------------------------------
# TC_API_010 - EVIDENCE RETRIEVAL
# ----------------------------------------

def test_evidence_retrieval(api_defect, sample_data):

    defect = get_defect(api_defect)

    evidence = defect["evidence"]

    assert len(evidence) == 1

    assert evidence[0]["evidence_id"] == (
        sample_data["defect"]["evidence"]["evidence_id"]
    )

    assert evidence[0]["evidence_status"] == "MISSING"

    assert evidence[0]["integrity_verified"] is False