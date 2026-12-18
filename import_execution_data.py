import argparse
import json

from pathlib import Path

from database.repositories.project_repository import (
    ProjectRepository
)

from database.repositories.execution_repository import (
    ExecutionRepository
)


def main():

    parser = argparse.ArgumentParser(
        description="Import execution reports into PostgreSQL"
    )

    parser.add_argument("--file", required=True)

    parser.add_argument(
        "--project-id",
        required=True,
        type=int
    )

    args = parser.parse_args()

    path = Path(args.file)

    if not path.is_file():
        raise FileNotFoundError(args.file)

    with path.open("r", encoding="utf-8") as file:

        report = json.load(file)

    if not report.get("execution_id"):

        raise ValueError(
            "Use an API execution report containing execution_id."
        )

    project_repository = ProjectRepository()

    project = project_repository.get_project(
        args.project_id
    )

    if project is None:
        raise ValueError("Project not found.")

    repository = ExecutionRepository()

    summary = repository.import_execution(
        project_id=project.id,
        report=report
    )

    print("=" * 60)
    print("BugPilot AI - Execution Data Import")
    print("=" * 60)

    print(f"\nProject: {project.project_name}")
    print(f"Execution ID: {report['execution_id']}")

    print("\nImport Summary:")

    for key, value in summary.items():

        label = key.replace("_", " ").title()

        print(f"{label}: {value}")

    print("\nExecution import completed successfully.")


if __name__ == "__main__":

    main()