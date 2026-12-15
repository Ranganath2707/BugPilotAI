import pytest

from fastapi.testclient import TestClient
from backend.app.main import app


client = TestClient(app)

BASE_URL = "/api/v1"

MISSING_SCAN_ID = "SCAN_" + "0" * 32
MISSING_EXECUTION_ID = "EXEC_" + "0" * 32
MISSING_DEFECT_ID = "DEF_" + "0" * 12


# 1. Health API

def test_health_api():

    response = client.get(f"{BASE_URL}/health")

    assert response.status_code == 200


# 2. Swagger Documentation

def test_swagger_documentation():

    response = client.get("/docs")

    assert response.status_code == 200


# 3. OpenAPI Schema

def test_openapi_schema():

    response = client.get("/openapi.json")

    assert response.status_code == 200
    assert "paths" in response.json()


# 4. Scanner Report List

def test_scanner_reports():

    response = client.get(
        f"{BASE_URL}/scanner/reports"
    )

    assert response.status_code == 200


# 5. Missing Scan Report

def test_missing_scan_report():

    response = client.get(
        f"{BASE_URL}/scanner/reports/{MISSING_SCAN_ID}"
    )

    assert response.status_code == 404


# 6. Unauthorized Website Scan

def test_unauthorized_scan():

    response = client.post(
        f"{BASE_URL}/scanner/scan",
        json={
            "url": "https://www.saucedemo.com/",
            "headless": True,
            "authorized": False
        }
    )

    assert response.status_code == 422


# 7. Unsupported Website

def test_unsupported_website():

    response = client.post(
        f"{BASE_URL}/scanner/scan",
        json={
            "url": "https://example.com/",
            "headless": True,
            "authorized": True
        }
    )

    assert response.status_code == 422


# 8. Execution Report List

def test_execution_reports():

    response = client.get(
        f"{BASE_URL}/execution/reports"
    )

    assert response.status_code == 200


# 9. Missing Execution Report

def test_missing_execution_report():

    response = client.get(
        f"{BASE_URL}/execution/reports/"
        f"{MISSING_EXECUTION_ID}"
    )

    assert response.status_code == 404


# 10. Invalid Review ID

def test_invalid_review_id():

    response = client.post(
        f"{BASE_URL}/execution/run",
        json={
            "review_id": "INVALID_ID",
            "headless": True
        }
    )

    assert response.status_code == 422


# 11. Defect List

def test_defect_list():

    response = client.get(
        f"{BASE_URL}/defects"
    )

    assert response.status_code == 200
    assert response.json()["success"] is True


# 12. Defect Statistics

def test_defect_statistics():

    response = client.get(
        f"{BASE_URL}/defects/stats"
    )

    assert response.status_code == 200
    assert "total_defects" in response.json()["data"]


# 13. Missing Defect

def test_missing_defect():

    response = client.get(
        f"{BASE_URL}/defects/{MISSING_DEFECT_ID}"
    )

    assert response.status_code == 404


# 14. Defect Status Filtering

def test_defect_status_filter():

    response = client.get(
        f"{BASE_URL}/defects",
        params={"status": "REJECTED"}
    )

    assert response.status_code == 200

    defects = response.json()["data"]["defects"]

    for defect in defects:
        assert defect["status"] == "REJECTED"


# 15. Invalid PDF Execution ID

def test_invalid_pdf_execution_id():

    response = client.post(
        f"{BASE_URL}/reports/pdf",
        json={
            "execution_id": "INVALID_ID"
        }
    )

    assert response.status_code == 422


# 16. Missing PDF Execution

def test_missing_pdf_execution():

    response = client.post(
        f"{BASE_URL}/reports/pdf",
        json={
            "execution_id": MISSING_EXECUTION_ID
        }
    )

    assert response.status_code == 404


# 17. Empty RTM Request

def test_empty_rtm_request():

    response = client.post(
        f"{BASE_URL}/reports/rtm",
        json={
            "execution_ids": []
        }
    )

    assert response.status_code == 422


# 18. Duplicate RTM Execution IDs

def test_duplicate_rtm_execution_ids():

    response = client.post(
        f"{BASE_URL}/reports/rtm",
        json={
            "execution_ids": [
                MISSING_EXECUTION_ID,
                MISSING_EXECUTION_ID
            ]
        }
    )

    assert response.status_code == 400


# 19-21. Negative Download Tests

@pytest.mark.parametrize(
    "report_type, filename, expected_status",
    [
        ("pdf", ".env", 400),
        ("word", "report.docx", 400),
        (
            "pdf",
            "BugPilot_AI_Report_20000101_000000_000000.pdf",
            404
        )
    ]
)
def test_invalid_report_download(
    report_type,
    filename,
    expected_status
):

    response = client.get(
        f"{BASE_URL}/reports/download/"
        f"{report_type}/{filename}"
    )

    assert response.status_code == expected_status