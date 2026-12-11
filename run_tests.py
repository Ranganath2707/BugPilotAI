
import argparse

from core.engine import TestExecutionEngine
from core.reporter import ReportGenerator


def main():

    parser = argparse.ArgumentParser(
        description="BugPilot AI - Dynamic Test Execution"
    )

    parser.add_argument(
        "--file",
        default="test_data/login_tests.json",
        help="Path to the JSON test case file"
    )

    parser.add_argument(
        "--headed",
        action="store_true",
        help="Run tests with a visible browser"
    )

    args = parser.parse_args()

    # Initialize execution engine

    engine = TestExecutionEngine(
        headless=not args.headed
    )

    # Execute test cases

    results = engine.run(args.file)

    # Initialize report generator

    reporter = ReportGenerator()

    # Calculate execution summary

    summary = reporter.generate_summary(results)

    print("\n" + "=" * 50)
    print("BUGPILOT AI - EXECUTION SUMMARY")
    print("=" * 50)

    print(
        "Total Test Cases:",
        summary["total_test_cases"]
    )

    print("Passed:", summary["passed"])

    print("Failed:", summary["failed"])

    print("Errors:", summary["errors"])

    print(
        f"Pass Percentage: "
        f"{summary['pass_percentage']:.2f}%"
    )

    print(
        f"Total Duration: "
        f"{summary['total_duration_seconds']:.2f} seconds"
    )

    # Generate execution reports

    reporter.generate_all_reports(
        results,
        args.file
    )

    if summary["failed"] or summary["errors"]:
        print("\nExecution completed with failures or errors.")
    else:
        print("\nAll test cases passed successfully.")

    return 1 if (
        summary["failed"] or summary["errors"]
    ) else 0


if __name__ == "__main__":

    raise SystemExit(main())
