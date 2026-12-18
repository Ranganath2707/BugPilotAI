import argparse
import json

from pathlib import Path

from database.repositories.project_repository import (
    ProjectRepository
)

from database.repositories.testing_repository import (
    TestingRepository
)


def load_json(file_path):

    path = Path(file_path)

    if not path.is_file():
        raise FileNotFoundError(
            f"File not found: {file_path}"
        )

    with path.open("r", encoding="utf-8") as file:

        return json.load(file)


def main():

    parser = argparse.ArgumentParser(
        description="Import BugPilot AI data into PostgreSQL"
    )

    parser.add_argument("--scan", required=True)
    parser.add_argument("--scenarios", required=True)
    parser.add_argument("--test-cases", required=True)

    args = parser.parse_args()

    scan_report = load_json(args.scan)

    scenario_report = load_json(args.scenarios)

    case_report = load_json(args.test_cases)

    website_url = scan_report[
        "website_data"
    ]["current_url"]

    project_repository = ProjectRepository()

    project_name = "Registration Demo Testing"

    projects = project_repository.get_all_projects()

    project = next(
        (
            item for item in projects
            if item.project_name == project_name
        ),
        None
    )

    if project is None:

        project = project_repository.create_project(
            project_name=project_name,
            website_url=website_url,
            description=(
                "AI-powered registration module testing"
            )
        )

    repository = TestingRepository()

    summary = repository.import_testing_data(
        project_id=project.id,
        scan_report=scan_report,
        scenario_report=scenario_report,
        case_report=case_report
    )

    print("=" * 60)
    print("BugPilot AI - PostgreSQL Data Import")
    print("=" * 60)

    print(f"Project ID: {project.id}")
    print(f"Project Name: {project.project_name}")

    print("\nImport Summary:")

    for key, value in summary.items():

        label = key.replace("_", " ").title()

        print(f"{label}: {value}")

    print("\nData import completed successfully.")


if __name__ == "__main__":

    main()