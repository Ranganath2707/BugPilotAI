import argparse
import json

from pathlib import Path

from database.repositories.approval_repository import (
    ApprovalRepository
)


def main():

    parser = argparse.ArgumentParser(
        description="Synchronize human approval records"
    )

    parser.add_argument(
        "--file",
        required=True
    )

    parser.add_argument(
        "--project-id",
        type=int,
        required=True
    )

    args = parser.parse_args()

    report_path = Path(args.file)

    with report_path.open(
        "r",
        encoding="utf-8"
    ) as file:

        review_report = json.load(file)

    repository = ApprovalRepository()

    summary = repository.synchronize_review(
        review_report=review_report,
        project_id=args.project_id
    )

    print("=" * 55)
    print("BugPilot AI - Human Approval Synchronization")
    print("=" * 55)

    for key, value in summary.items():

        print(
            f"{key.replace('_', ' ').title()}: {value}"
        )

    print("\nSynchronization completed successfully.")


if __name__ == "__main__":

    main()