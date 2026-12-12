import argparse
import json

from defect_engine.defect_manager import DefectManager


def main():

    parser = argparse.ArgumentParser(
        description="BugPilot AI - Defect Management System"
    )

    commands = parser.add_subparsers(
        dest="command",
        required=True
    )

    # Import defects

    import_parser = commands.add_parser(
        "import",
        help="Import AI-generated defect drafts"
    )

    import_parser.add_argument("--file", required=True)

    # List defects

    list_parser = commands.add_parser(
        "list",
        help="List and filter defects"
    )

    list_parser.add_argument("--status")
    list_parser.add_argument("--severity")
    list_parser.add_argument("--priority")
    list_parser.add_argument("--search")

    # View defect details

    view_parser = commands.add_parser(
        "view",
        help="View complete defect details"
    )

    view_parser.add_argument("--id", required=True)

    # Human review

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

    # Developer assignment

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

    # Status update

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

    # Defect history

    history_parser = commands.add_parser(
        "history",
        help="Display defect activity history"
    )

    history_parser.add_argument("--id", required=True)

    # Statistics

    commands.add_parser(
        "stats",
        help="Display defect statistics"
    )

    args = parser.parse_args()

    print("=" * 65)
    print("BUGPILOT AI - DEFECT MANAGEMENT SYSTEM")
    print("=" * 65)

    try:

        manager = DefectManager()

        if args.command == "import":

            summary = manager.import_report(args.file)

            print("\nIMPORT SUMMARY")
            print(json.dumps(summary, indent=4))

            return 1 if summary["errors"] else 0

        elif args.command == "list":

            defects = manager.list_defects(
                status=args.status,
                severity=args.severity,
                priority=args.priority,
                search=args.search
            )

            print("\nTotal Records:", len(defects))

            for defect in defects:

                print("\n" + "-" * 65)

                print("Defect ID:", defect["defect_id"])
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

        elif args.command == "view":

            details = manager.get_defect_details(args.id)

            print(json.dumps(
                details,
                indent=4,
                ensure_ascii=False
            ))

        elif args.command == "review":

            status = manager.review_defect(
                args.id,
                args.decision,
                args.reviewer,
                args.comments
            )

            print("Defect ID:", args.id)
            print("Reviewer:", args.reviewer)
            print("Decision:", args.decision)
            print("New Status:", status)
            print("Review completed successfully")

        elif args.command == "assign":

            status = manager.assign_defect(
                args.id,
                args.developer,
                args.by
            )

            print("Defect ID:", args.id)
            print("Assigned To:", args.developer)
            print("New Status:", status)
            print("Assignment completed successfully")

        elif args.command == "update":

            status = manager.update_status(
                args.id,
                args.status,
                args.by,
                args.comments
            )

            print("Defect ID:", args.id)
            print("Updated By:", args.by)
            print("New Status:", status)
            print("Status updated successfully")

        elif args.command == "history":

            history = manager.get_history(args.id)

            print("\nDEFECT HISTORY")

            print(json.dumps(
                history,
                indent=4,
                ensure_ascii=False
            ))

        elif args.command == "stats":

            print(json.dumps(
                manager.get_statistics(),
                indent=4
            ))

        return 0

    except Exception as error:

        print("Operation Failed:", str(error))

        return 1


if __name__ == "__main__":

    raise SystemExit(main())