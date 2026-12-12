import pytest

from traceability_engine.rtm_generator import RTMGenerator


@pytest.fixture
def generator(tmp_path):

    instance = RTMGenerator()

    instance.output_dir = tmp_path

    return instance


def test_uncovered_requirement(generator):

    status = generator.determine_status([], {})

    assert status == "UNCOVERED"


def test_not_executed_requirement(generator):

    status = generator.determine_status(
        ["TC_001"],
        {}
    )

    assert status == "NOT_EXECUTED"


def test_passed_requirement(generator):

    results = {
        "TC_001": {"status": "PASS"},
        "TC_002": {"status": "PASS"}
    }

    status = generator.determine_status(
        ["TC_001", "TC_002"],
        results
    )

    assert status == "PASS"


def test_failed_requirement(generator):

    results = {
        "TC_001": {"status": "PASS"},
        "TC_002": {"status": "FAIL"}
    }

    status = generator.determine_status(
        ["TC_001", "TC_002"],
        results
    )

    assert status == "FAIL"


def test_error_requirement(generator):

    results = {
        "TC_001": {"status": "ERROR"}
    }

    status = generator.determine_status(
        ["TC_001"],
        results
    )

    assert status == "ERROR"


def test_partially_executed_requirement(generator):

    results = {
        "TC_001": {"status": "PASS"}
    }

    status = generator.determine_status(
        ["TC_001", "TC_002"],
        results
    )

    assert status == "PARTIALLY_EXECUTED"


def test_unknown_test_case_mapping(generator):

    requirements = [
        {"requirement_id": "REQ_001"}
    ]

    mappings = [
        {
            "requirement_id": "REQ_001",
            "test_case_ids": ["INVALID_TC"]
        }
    ]

    with pytest.raises(
        ValueError,
        match="Unknown test case"
    ):

        generator.validate_mappings(
            requirements,
            mappings,
            {}
        )


def test_unknown_requirement_mapping(generator):

    mappings = [
        {
            "requirement_id": "INVALID_REQ",
            "test_case_ids": []
        }
    ]

    with pytest.raises(
        ValueError,
        match="Unknown requirement"
    ):

        generator.validate_mappings(
            [],
            mappings,
            {}
        )


def test_registration_requirement_coverage(generator):

    report = generator.generate(
        requirements_file=(
            "requirements/registration_requirements.json"
        ),
        mapping_file=(
            "requirements/registration_mapping.json"
        ),
        test_case_files=[
            "test_data/registration_tests.json",
            "test_data/boundary_tests.json"
        ],
        execution_files=[]
    )

    summary = report["summary"]

    assert summary["total_requirements"] == 10

    assert summary["covered_requirements"] == 6

    assert summary["uncovered_requirements"] == 4

    assert summary["requirement_coverage_percentage"] == 60.0

    assert summary["total_mapped_test_cases"] == 9

    assert summary["executed_mapped_test_cases"] == 0


def test_rtm_report_export(generator):

    from openpyxl import load_workbook

    report = generator.generate(
        requirements_file=(
            "requirements/registration_requirements.json"
        ),
        mapping_file=(
            "requirements/registration_mapping.json"
        ),
        test_case_files=[
            "test_data/registration_tests.json",
            "test_data/boundary_tests.json"
        ],
        execution_files=[]
    )

    json_path = generator.export_json(report)

    excel_path = generator.export_excel(report)

    assert json_path.is_file()

    assert excel_path.is_file()

    workbook = load_workbook(excel_path)

    try:

        assert workbook.sheetnames == [
            "RTM Summary",
            "Traceability Matrix",
            "Test Case Mapping",
            "Coverage Gaps"
        ]

        assert workbook["Traceability Matrix"].max_row == 11

        assert workbook["Coverage Gaps"].max_row == 5

    finally:

        workbook.close()