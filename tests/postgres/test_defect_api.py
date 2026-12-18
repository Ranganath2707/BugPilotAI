from fastapi import FastAPI
from fastapi.testclient import TestClient

from backend.app.routers.defect import router
from database.repositories.defect_adapter import DefectAdapter


app = FastAPI()

app.include_router(
    router,
    prefix="/api/v1"
)

client = TestClient(app)


def test_defect_list(defect_repository):

    response = client.get(
        "/api/v1/defects"
    )

    assert response.status_code == 200
    assert response.json()["success"] is True
    assert "defects" in response.json()["data"]


def test_defect_statistics(defect_repository):

    response = client.get(
        "/api/v1/defects/stats"
    )

    assert response.status_code == 200

    data = response.json()["data"]

    assert "total_defects" in data
    assert "status_distribution" in data
    assert "severity_distribution" in data
    assert "priority_distribution" in data


def test_project_filter(defect_repository):

    response = client.get(
        "/api/v1/defects",
        params={"project_id": 999999999}
    )

    assert response.status_code == 200

    assert response.json()["data"]["total_defects"] == 0


def test_invalid_project_id(defect_repository):

    response = client.get(
        "/api/v1/defects",
        params={"project_id": -1}
    )

    assert response.status_code == 422


def test_invalid_defect_id(defect_repository):

    response = client.get(
        "/api/v1/defects/INVALID123"
    )

    assert response.status_code == 400


def test_nonexistent_defect(defect_repository):

    response = client.get(
        "/api/v1/defects/DEF_000000000000"
    )

    assert response.status_code == 404


def test_nonexistent_defect_history(defect_repository):

    response = client.get(
        "/api/v1/defects/DEF_000000000000/history"
    )

    assert response.status_code == 404


def test_invalid_review_decision(defect_repository):

    response = client.post(
        "/api/v1/defects/DEF_000000000000/review",
        json={
            "decision": "INVALID",
            "reviewer": "Test Reviewer",
            "comments": "Testing request validation"
        }
    )

    assert response.status_code == 422


def test_import_without_project_id(defect_repository):

    response = client.post(
        "/api/v1/defects/import",
        json={
            "evidence_report_id": "EVR_" + "A" * 32
        }
    )

    assert response.status_code == 422


def test_invalid_status_transition_request(defect_repository):

    response = client.patch(
        "/api/v1/defects/DEF_000000000000/status",
        json={
            "new_status": "INVALID",
            "changed_by": "Tester",
            "comments": "Testing status validation"
        }
    )

    assert response.status_code == 422