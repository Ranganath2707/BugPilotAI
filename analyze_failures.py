import argparse

from defect_engine.failure_analyzer import FailureAnalyzer


def main():

    parser = argparse.ArgumentParser(
        description="BugPilot AI - Failure Analyzer"
    )

    parser.add_argument(
        "--file",
        required=True,
        help="Path to the execution report JSON file"
    )

    args = parser.parse_args()

    print("=" * 65)
    print("BUGPILOT AI - FAILED TEST RESULT ANALYZER")
    print("=" * 65)

    try:

        analyzer = FailureAnalyzer()

        execution_report = analyzer.load_report(
            args.file
        )

        analysis = analyzer.analyze_report(
            execution_report
        )

        analysis["source_execution_report"] = args.file

        output_path = analyzer.save_report(
            analysis
        )

        for failure in analysis["failures"]:

            print("\n" + "=" * 65)

            print("Failure ID:", failure["failure_id"])

            print("Test Case ID:", failure["test_case_id"])

            print("Scenario:", failure["scenario"])

            print("Status:", failure["execution_status"])

            print("Category:", failure["failure_category"])

            print("\nEXPECTED RESULT")

            print(failure["expected_result"])

            print("\nACTUAL RESULT")

            print(failure["actual_result"])

            print("\nERROR MESSAGE")

            print(failure["error_message"])

            print("\nFailed Step:", failure["failed_step"])

            print("Failed Action:", failure["failed_action"])

            print("Possible Cause:", failure["possible_cause"])

            print(
                "Recommended Action:",
                failure["recommended_action"]
            )

            print(
                "Screenshot:",
                failure["screenshot_path"]
            )

            print(
                "Evidence Available:",
                failure["evidence_available"]
            )

            print(
                "Defect Status:",
                failure["defect_status"]
            )

        if not analysis["failures"]:

            print("\nNo failed or errored test cases found.")

        print("\n" + "=" * 65)
        print("FAILURE ANALYSIS SUMMARY")
        print("=" * 65)

        for key, value in analysis["summary"].items():

            print(
                key.replace("_", " ").title(),
                ":",
                value
            )

        print("\nFAILURE CATEGORY DISTRIBUTION")

        for category, count in analysis[
            "failure_categories"
        ].items():

            print(category, ":", count)

        print("\nSaved Report:", output_path)

        print("Failure Analysis Status: SUCCESS")

        return 0

    except Exception as error:

        print("\nFailure Analysis Status: FAILED")

        print("Error:", str(error))

        return 1


if __name__ == "__main__":

    raise SystemExit(main())