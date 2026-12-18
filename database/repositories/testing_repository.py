from sqlalchemy import select

from database.postgres_connection import SessionLocal
from database.models import (
    Project,
    WebsiteScan,
    TestScenario,
    TestCase
)


class TestingRepository:

    def import_testing_data(
        self,
        project_id,
        scan_report,
        scenario_report,
        case_report
    ):

        source_scan_id = scan_report["scan_id"]

        if scenario_report["source_scan_id"] != source_scan_id:
            raise ValueError("Scenario scan ID mismatch.")

        if case_report["source_scan_id"] != source_scan_id:
            raise ValueError("Test case scan ID mismatch.")

        if (
            case_report["source_scenario_generation_id"]
            != scenario_report["generation_id"]
        ):
            raise ValueError("Scenario generation ID mismatch.")

        summary = {
            "scans_imported": 0,
            "scenarios_imported": 0,
            "test_cases_imported": 0,
            "duplicates_skipped": 0
        }

        with SessionLocal.begin() as db:

            project = db.get(Project, project_id)

            if project is None:
                raise ValueError("Project not found.")

            if project.status != "ACTIVE":
                raise ValueError("Project must be active.")

            website_data = scan_report["website_data"]

            if website_data["current_url"] != project.website_url:
                raise ValueError("Project website URL mismatch.")

            # IMPORT WEBSITE SCAN

            scan = db.scalar(
                select(WebsiteScan).where(
                    WebsiteScan.scan_id == source_scan_id
                )
            )

            if scan is None:

                scan = WebsiteScan(
                    scan_id=source_scan_id,
                    project_id=project_id,
                    website_url=website_data["current_url"],
                    page_title=website_data.get("page_title"),
                    total_elements=website_data.get(
                        "total_elements", 0
                    ),
                    scan_data=scan_report
                )

                db.add(scan)
                db.flush()

                summary["scans_imported"] += 1

            else:

                if scan.project_id != project_id:
                    raise ValueError(
                        "Scan belongs to another project."
                    )

                summary["duplicates_skipped"] += 1

            # IMPORT TEST SCENARIOS

            scenario_mapping = {}

            for item in scenario_report["test_scenarios"]:

                scenario = db.scalar(
                    select(TestScenario).where(
                        TestScenario.generation_id
                        == scenario_report["generation_id"],
                        TestScenario.scenario_id
                        == item["scenario_id"]
                    )
                )

                if scenario is None:

                    scenario = TestScenario(
                        scan_id=scan.id,
                        generation_id=scenario_report[
                            "generation_id"
                        ],
                        scenario_id=item["scenario_id"],
                        title=item["title"],
                        description=item.get("description"),
                        scenario_type=item["type"],
                        technique=item.get("technique"),
                        priority=item["priority"],
                        expected_behavior=item[
                            "expected_behavior"
                        ],
                        requires_review=item.get(
                            "requires_review", True
                        ),
                        scenario_data=item
                    )

                    db.add(scenario)
                    db.flush()

                    summary["scenarios_imported"] += 1

                else:

                    if scenario.scan_id != scan.id:
                        raise ValueError(
                            "Scenario belongs to another scan."
                        )

                    summary["duplicates_skipped"] += 1

                scenario_mapping[item["scenario_id"]] = (
                    scenario.id
                )

            # IMPORT TEST CASES

            for item in case_report["test_cases"]:

                scenario_id = scenario_mapping.get(
                    item["scenario_id"]
                )

                if scenario_id is None:
                    raise ValueError(
                        "Related scenario was not found."
                    )

                existing_case = db.scalar(
                    select(TestCase).where(
                        TestCase.generation_id
                        == case_report["generation_id"],
                        TestCase.test_case_id
                        == item["test_case_id"]
                    )
                )

                if existing_case is not None:

                    if existing_case.scenario_id != scenario_id:
                        raise ValueError(
                            "Test case scenario mismatch."
                        )

                    summary["duplicates_skipped"] += 1
                    continue

                test_case = TestCase(
                    scenario_id=scenario_id,
                    generation_id=case_report[
                        "generation_id"
                    ],
                    test_case_id=item["test_case_id"],
                    title=item["scenario"],
                    test_type=item["type"],
                    priority=item["priority"],
                    technique=item.get("technique"),
                    preconditions=item.get(
                        "preconditions", []
                    ),
                    test_data=item.get("test_data", {}),
                    manual_steps=item.get(
                        "manual_steps", []
                    ),
                    automation_steps=item.get("steps", []),
                    expected_result=item["expected_result"],
                    automation_supported=item.get(
                        "automation_supported", False
                    ),
                    approval_status="PENDING",
                    requires_review=True
                )

                db.add(test_case)

                summary["test_cases_imported"] += 1

        return summary