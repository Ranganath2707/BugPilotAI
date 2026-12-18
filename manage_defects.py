import argparse
import json
from pathlib import Path

from sqlalchemy.exc import SQLAlchemyError
from database.repositories.defect_adapter import DefectAdapter


def main():

    parser = argparse.ArgumentParser(
        description="BugPilot AI - PostgreSQL Defect Management"
    )

    commands = parser.add_subparsers(
        dest="command",
        required=True
    )

    # ----------------------------------------
    # IMPORT DEFECTS
    # ----------------------------------------

    import_parser = commands.add_parser(
        "import",
        help="Import AI-generated defect drafts"
    )

    import_parser.add_argument(
        "--file",
        required=True
    )

    import_parser.add_argument(
        "--project-id",
        type=int,
        required=True
    )

    # ----------------------------------------
    # LIST DEFECTS
    # ----------------------------------------

    list_parser = commands.add_parser(
        "list",
        help="List and filter defects"
    )

    list_parser.add_argument("--status")
    list_parser.add_argument("--severity")
    list_parser.add_argument("--priority")
    list_parser.add_argument("--search")
    list_parser.add_argument("--project-id", type=int)

    # ----------------------------------------
    # VIEW DEFECT DETAILS
    # ----------------------------------------

    view_parser = commands.add_parser(
        "view",
        help="View complete defect details"
    )

    view_parser.add_argument("--id", required=True)

    # ----------------------------------------
    # HUMAN REVIEW
    # ----------------------------------------

    review_parser = commands.add_parser(
        "review",
        help="Approve or reject a defect"
    )

    review_parser.add_argument("--id", required=True)

    review_parser.add_argument(
        "--decision",
        choices=["APPROVE", "REJECT"],
        required=True
    )

    review_parser.add_argument(
        "--reviewer",
        required=True
    )

    review_parser.add_argument(
        "--comments",
        required=True
    )

    # ----------------------------------------
    # DEVELOPER ASSIGNMENT
    # ----------------------------------------

    assign_parser = commands.add_parser(
        "assign",
        help="Assign a confirmed defect"
    )

    assign_parser.add_argument("--id", required=True)

    assign_parser.add_argument(
        "--developer",
        required=True
    )

    assign_parser.add_argument(
        "--by",
        required=True
    )

    # ----------------------------------------
    # UPDATE DEFECT STATUS
    # ----------------------------------------

    update_parser = commands.add_parser(
        "update",
        help="Update defect lifecycle status"
    )

    update_parser.add_argument("--id", required=True)

    update_parser.add_argument(
        "--status",
        choices=[
            "IN_PROGRESS",
            "FIXED",
            "RETEST",
            "REOPENED",
            "CLOSED"
        ],
        required=True
    )

    update_parser.add_argument("--by", required=True)

    update_parser.add_argument(
        "--comments",
        required=True
    )

    # ----------------------------------------
    # DEFECT HISTORY
    # ----------------------------------------

    history_parser = commands.add_parser(
        "history",
        help="Display defect activity history"
    )

    history_parser.add_argument("--id", required=True)

    # ----------------------------------------
    # DEFECT STATISTICS
    # ----------------------------------------

    stats_parser = commands.add_parser(
        "stats",
        help="Display defect statistics"
    )

    stats_parser.add_argument(
        "--project-id",
        type=int
    )

    args = parser.parse_args()

    project_id = getattr(args, "project_id", None)

    if project_id is not None and project_id <= 0:
        parser.error("Project ID must be greater than zero")

    print("=" * 65)
    print("BUGPILOT AI - DEFECT MANAGEMENT SYSTEM")
    print("Database: PostgreSQL")
    print("=" * 65)

    try:

        manager = DefectAdapter()

        # ----------------------------------------
        # IMPORT
        # ----------------------------------------

        if args.command == "import":

            file_path = Path(args.file)

            if not file_path.is_file():
                raise FileNotFoundError(
                    f"Report not found: {file_path}"
                )

            with file_path.open(
                "r",
                encoding="utf-8-sig"
            ) as file:

                report = json.load(file)

            if not isinstance(report, dict):
                raise ValueError(
                    "Invalid evidence report format"
                )

            summary = manager.import_report(
                project_id=args.project_id,
                report=report
            )

            print("\nIMPORT SUMMARY")

            print(json.dumps(
                summary,
                indent=4,
                ensure_ascii=False
            ))

            return 1 if summary["errors"] else 0

        # ----------------------------------------
        # LIST
        # ----------------------------------------

        elif args.command == "list":

            defects = manager.list_defects(
                status=args.status,
                severity=args.severity,
                priority=args.priority,
                search=args.search,
                project_id=args.project_id
            )

            print("\nTotal Records:", len(defects))

            for defect in defects:

                print("\n" + "-" * 65)

                print("Defect ID:", defect["defect_id"])
                print("Project ID:", defect["project_id"])
                print("Test Case:", defect["test_case_id"])
                print("Title:", defect["title"])
                print("Issue Type:", defect["issue_type"])
                print("Severity:", defect["severity"])
                print("Priority:", defect["priority"])
                print("Status:", defect["status"])

                print(
                    "Assigned To:",
                    defect["assigned_to"] or "Unassigned"
                )

        # ----------------------------------------
        # VIEW
        # ----------------------------------------

        elif args.command == "view":

            details = manager.get_defect_details(
                args.id
            )

            print(json.dumps(
                details,
                indent=4,
                ensure_ascii=False
            ))

        # ----------------------------------------
        # REVIEW
        # ----------------------------------------

        elif args.command == "review":

            manager.review_defect(
                args.id,
                args.decision,
                args.reviewer,
                args.comments
            )

            details = manager.get_defect_details(
                args.id
            )

            print("Defect ID:", args.id)
            print("Reviewer:", args.reviewer)
            print("Decision:", args.decision)
            print("New Status:", details["status"])
            print("Review completed successfully")

        # ----------------------------------------
        # ASSIGN
        # ----------------------------------------

        elif args.command == "assign":

            manager.assign_defect(
                args.id,
                args.developer,
                args.by
            )

            details = manager.get_defect_details(
                args.id
            )

            print("Defect ID:", args.id)
            print("Assigned To:", args.developer)
            print("New Status:", details["status"])
            print("Assignment completed successfully")

        # ----------------------------------------
        # UPDATE
        # ----------------------------------------

        elif args.command == "update":

            manager.update_status(
                args.id,
                args.status,
                args.by,
                args.comments
            )

            details = manager.get_defect_details(
                args.id
            )

            print("Defect ID:", args.id)
            print("Updated By:", args.by)
            print("New Status:", details["status"])
            print("Status updated successfully")

        # ----------------------------------------
        # HISTORY
        # ----------------------------------------

        elif args.command == "history":

            history = manager.get_history(
                args.id
            )

            print("\nDEFECT HISTORY")

            print(json.dumps(
                history,
                indent=4,
                ensure_ascii=False
            ))

        # ----------------------------------------
        # STATISTICS
        # ----------------------------------------

        elif args.command == "stats":

            statistics = manager.get_statistics(
                project_id=args.project_id
            )

            print(json.dumps(
                statistics,
                indent=4,
                ensure_ascii=False
            ))

        return 0

    except SQLAlchemyError:

        print(
            "Operation Failed: PostgreSQL database error."
        )

        print(
            "Check the database connection and configuration."
        )

        return 1

    except (
        ValueError,
        PermissionError,
        OSError
    ) as error:

        print("Operation Failed:", str(error))

        return 1

    except Exception:

        print(
            "Operation Failed: Unexpected application error."
        )

        return 1


if __name__ == "__main__":

    raise SystemExit(main())