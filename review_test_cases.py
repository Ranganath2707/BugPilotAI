import argparse
import json

from ai_engine.review_manager import ReviewManager


def display_test_case(test_case, index, total):

    print("\n" + "=" * 65)

    print(f"REVIEWING TEST CASE {index} OF {total}")

    print("=" * 65)

    print("Test Case ID:", test_case["test_case_id"])

    print("Scenario ID:", test_case["scenario_id"])

    print("Scenario:", test_case["scenario"])

    print("Type:", test_case["type"])

    print("Priority:", test_case["priority"])

    print("Technique:", test_case["technique"])

    print(
        "Automation Supported:",
        test_case["automation_supported"]
    )

    print(
        "Requires Review:",
        test_case["requires_review"]
    )

    print(
        "Current Approval Status:",
        test_case.get("approval_status", "PENDING")
    )

    print("\nPRECONDITIONS")

    for item in test_case.get("preconditions", []):

        print("-", item)

    print("\nTEST DATA")

    print(
        json.dumps(
            test_case.get("test_data", {}),
            indent=4,
            ensure_ascii=False
        )
    )

    print("\nMANUAL TEST STEPS")

    for number, step in enumerate(
        test_case.get("manual_steps", []),
        start=1
    ):

        print(f"{number}. {step}")

    print("\nAUTOMATION STEPS")

    if test_case.get("steps"):

        for number, step in enumerate(
            test_case["steps"],
            start=1
        ):

            print(f"{number}. {step}")

    else:

        print("Manual-only test case")

    print("\nEXPECTED RESULT")

    print(test_case["expected_result"])


def get_review_decision():

    while True:

        print("\nREVIEW OPTIONS")

        print("A - Approve")

        print("R - Reject")

        print("S - Skip")

        print("Q - Stop and save progress")

        decision = input(
            "\nEnter your decision: "
        ).strip().upper()

        if decision in ("A", "R", "S", "Q"):

            return decision

        print("Invalid option. Please enter A, R, S or Q.")


def main():

    parser = argparse.ArgumentParser(
        description="BugPilot AI - Human Review System"
    )

    parser.add_argument(
        "--file",
        required=True,
        help="AI-generated test case JSON file"
    )

    parser.add_argument(
        "--reviewer",
        required=True,
        help="Name of the software tester"
    )

    args = parser.parse_args()

    print("=" * 65)

    print("BUGPILOT AI - HUMAN REVIEW AND APPROVAL SYSTEM")

    print("=" * 65)

    try:

        if not args.reviewer.strip():

            raise ValueError(
                "Reviewer name cannot be empty"
            )

        manager = ReviewManager()

        original_data = manager.load_test_cases(
            args.file
        )

        test_cases = original_data["test_cases"]

        reviewed_cases = []

        total = len(test_cases)

        print(
            "\nApplication:",
            original_data["application_name"]
        )

        print("Reviewer:", args.reviewer)

        print("Total Test Cases:", total)

        print(
            "\nReview the test data, automation steps, "
            "locators and expected results before approval."
        )

        for index, test_case in enumerate(
            test_cases,
            start=1
        ):

            display_test_case(
                test_case,
                index,
                total
            )

            decision = get_review_decision()

            if decision == "Q":

                reviewed_cases.extend(
                    test_cases[index - 1:]
                )

                print("\nReview stopped by user.")

                break

            if decision == "A":

                status = "APPROVED"

            elif decision == "R":

                status = "REJECTED"

            else:

                status = "PENDING"

            comments = input(
                "Review comments (optional): "
            ).strip()

            if status == "REJECTED" and not comments:

                comments = input(
                    "Enter rejection reason: "
                ).strip()

            reviewed_case = manager.review_case(
                test_case=test_case,
                decision=status,
                reviewer=args.reviewer,
                comments=comments
            )

            reviewed_cases.append(
                reviewed_case
            )

            print(
                "\nReview Decision:",
                status
            )

        report = manager.create_review_report(
            original_data=original_data,
            reviewed_cases=reviewed_cases,
            reviewer=args.reviewer
        )

        review_path = manager.save_review_report(
            report
        )

        approved_path = manager.export_approved_cases(
            report
        )

        print("\n" + "=" * 65)

        print("HUMAN REVIEW SUMMARY")

        print("=" * 65)

        for key, value in report["review_summary"].items():

            print(
                key.replace("_", " ").title(),
                ":",
                value
            )

        print(
            "\nReview Status:",
            report["review_status"]
        )

        print(
            "Reviewed Report:",
            review_path
        )

        if approved_path:

            print(
                "Approved Execution File:",
                approved_path
            )

        else:

            print(
                "No approved automation-supported "
                "test cases available."
            )

        print("\nHuman Review System Status: SUCCESS")

        print(
            "Execution must wait until the engine "
            "approval gate is implemented."
        )

        return 0

    except Exception as error:

        print("\nHuman Review System Status: FAILED")

        print("Error:", str(error))

        return 1


if __name__ == "__main__":

    raise SystemExit(main())