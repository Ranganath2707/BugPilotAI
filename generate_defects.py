import argparse
import json

from defect_engine.defect_generator import DefectGenerator


def main():

    parser = argparse.ArgumentParser(
        description="BugPilot AI - Intelligent Defect Generator"
    )

    parser.add_argument(
        "--file",
        required=True,
        help="Path to failure analysis report"
    )

    parser.add_argument(
        "--requirements",
        default="",
        help="Known application requirements"
    )

    parser.add_argument(
        "--count",
        type=int,
        default=10,
        help="Maximum number of failures to analyze"
    )

    parser.add_argument(
        "--allow-ai",
        action="store_true",
        help="Authorize sending reviewed failure data to Gemini"
    )

    args = parser.parse_args()

    print("=" * 65)
    print("BUGPILOT AI - INTELLIGENT DEFECT GENERATOR")
    print("=" * 65)

    if not args.allow_ai:

        print(
            "Review the failure report for sensitive data "
            "before sending information to Gemini."
        )

        print("Use --allow-ai after reviewing the data.")

        return 1

    try:

        generator = DefectGenerator()

        failure_report = generator.load_failure_report(
            args.file
        )

        print("AI Model:", generator.ai.model)

        print(
            "Total Failures:",
            len(failure_report["failures"])
        )

        report = generator.generate_report(
            failure_report=failure_report,
            requirements=args.requirements,
            max_failures=args.count
        )

        output_path = generator.save_report(report)

        for defect in report["defects"]:

            print("\n" + "=" * 65)

            print("Defect ID:", defect["defect_id"])

            print("Test Case ID:", defect["test_case_id"])

            print("Title:", defect["title"])

            print("Module:", defect["module"])

            print("Issue Type:", defect["issue_type"])

            print("Severity:", defect["severity"])

            print("Priority:", defect["priority"])

            print("\nDESCRIPTION")

            print(defect["description"])

            print("\nPRECONDITIONS")

            for item in defect["preconditions"]:

                print("-", item)

            print("\nSTEPS TO REPRODUCE")

            for index, step in enumerate(
                defect["steps_to_reproduce"],
                start=1
            ):

                print(f"{index}. {step}")

            print("\nEXPECTED RESULT")

            print(defect["expected_result"])

            print("\nACTUAL RESULT")

            print(defect["actual_result"])

            print("\nPOSSIBLE ROOT CAUSE")

            print(defect["possible_root_cause"])

            print("\nAI RECOMMENDATION")

            print(defect["recommendation"])

            print("\nCLASSIFICATION REASON")

            print(defect["reasoning"])

            print("\nMISSING INFORMATION")

            for item in defect["missing_information"]:

                print("-", item)

            print(
                "\nScreenshot:",
                defect["screenshot_path"]
            )

            print(
                "Defect Status:",
                defect["defect_status"]
            )

            print(
                "Review Status:",
                defect["review_status"]
            )

        print("\n" + "=" * 65)
        print("DEFECT GENERATION SUMMARY")
        print("=" * 65)

        print(
            json.dumps(
                report["summary"],
                indent=4
            )
        )

        print(
            "\nGeneration Errors:",
            len(report["generation_errors"])
        )

        print("Saved Report:", output_path)

        print(
            "Defect Generation Status:",
            report["generation_status"]
        )

        print(
            "\nIMPORTANT: All generated issue drafts "
            "require human verification."
        )

        return (
            0 if report["generation_status"] == "SUCCESS"
            else 1
        )

    except Exception as error:

        print("\nDefect Generation Status: FAILED")

        print("Error:", str(error))

        return 1


if __name__ == "__main__":

    raise SystemExit(main())