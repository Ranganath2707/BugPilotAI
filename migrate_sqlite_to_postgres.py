import argparse

from database.repositories.migration_repository import (
    MigrationRepository
)


def main():

    parser = argparse.ArgumentParser(
        description="BugPilot AI database migration"
    )

    parser.add_argument(
        "--source",
        default="database/bugpilot.db"
    )

    parser.add_argument(
        "--project-id",
        type=int,
        required=True
    )

    args = parser.parse_args()

    print("=" * 60)
    print("BugPilot AI - SQLite to PostgreSQL Migration")
    print("=" * 60)

    print(f"\nSource Database: {args.source}")
    print(f"Target Project ID: {args.project_id}")

    repository = MigrationRepository(args.source)

    summary = repository.migrate(
        project_id=args.project_id
    )

    print("\nMigration Summary:")

    for key, value in summary.items():

        label = key.replace("_", " ").title()

        print(f"{label}: {value}")

    print("\nDatabase migration completed successfully.")


if __name__ == "__main__":

    main()