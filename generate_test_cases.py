import argparse

from ai_engine.test_case_generator import TestCaseGenerator


def main():

    parser = argparse.ArgumentParser(
        description="BugPilot AI - AI Test Case Generator"
    )

    parser.add_argument(
        "--scan",
        required=True,
        help="Processed website scan report"
    )

    parser.add_argument(
        "--scenarios",
        required=True,
        help="Generated test scenario report"
    )

    parser.add_argument(
        "--test-data",
        default=None,
        help="Automatically generated BVA and EP test data"
    )

    parser.add_argument(
        "--requirements",
        default=""
    )

    parser.add_argument(
        "--count",
        type=int,
        default=10
    )

    parser.add_argument(
        "--extra-locator",
        action="append",
        default=[]
    )

    parser.add_argument(
        "--allow-ai",
        action="store_true"
    )

    args = parser.parse_args()

    print("=" * 55)
    print("BUGPILOT AI - AI TEST CASE GENERATOR")
    print("=" * 55)

    if not args.allow_ai:

        print(
            "Review the input data before sending it to AI."
        )

        print(
            "Use --allow-ai to authorize AI generation."
        )

        return 1

    try:

        generator = TestCaseGenerator()

        context = generator.load_json(
            args.scan
        )

        scenario_data = generator.load_json(
            args.scenarios
        )

        boundary_test_data = []

        if args.test_data:

            test_data_report = generator.load_json(
                args.test_data
            )

            if (
                test_data_report["source_scan_id"]
                != context["source_scan_id"]
            ):

                raise ValueError(
                    "Scan and test data reports do not match"
                )

            boundary_test_data = test_data_report["fields"]

            print(
                "Intelligent Test Data:",
                test_data_report["summary"]["total_test_data"]
            )

        print(
            "Application:",
            context["application_name"]
        )

        print(
            "AI Model:",
            generator.ai.model
        )

        print(
            "Source Scenarios:",
            len(scenario_data["test_scenarios"])
        )

        print(
            "Requested Test Cases:",
            args.count
        )

        print(
            "Supported Automation Actions:",
            len(generator.supported_actions)
        )

        result = generator.generate(
            context=context,
            scenario_data=scenario_data,
            requirements=args.requirements,
            max_cases=args.count,
            extra_locators=args.extra_locator,
            boundary_test_data=boundary_test_data
        )

        output_path = generator.save_test_cases(
            result
        )

        for test_case in result["test_cases"]:

            print("\n" + "=" * 55)

            print(
                "Test Case ID:",
                test_case["test_case_id"]
            )

            print(
                "Scenario ID:",
                test_case["scenario_id"]
            )

            print(
                "Scenario:",
                test_case["scenario"]
            )

            print(
                "Type:",
                test_case["type"]
            )

            print(
                "Priority:",
                test_case["priority"]
            )

            print(
                "Technique:",
                test_case["technique"]
            )

            print("\nPRECONDITIONS")

            for item in test_case["preconditions"]:

                print("-", item)

            print("\nTEST DATA")

            for key, value in test_case["test_data"].items():

                print(f"{key}: {value}")

            print("\nMANUAL TEST STEPS")

            for index, step in enumerate(
                test_case["manual_steps"],
                start=1
            ):

                print(f"{index}. {step}")

            print("\nAUTOMATION STEPS")

            if test_case["steps"]:

                for index, step in enumerate(
                    test_case["steps"],
                    start=1
                ):

                    print(f"{index}. {step}")

            else:

                print("Manual-only test case")

            print(
                "\nExpected Result:",
                test_case["expected_result"]
            )

            print(
                "Automation Supported:",
                test_case["automation_supported"]
            )

            print(
                "Requires Review:",
                test_case["requires_review"]
            )

            print(
                "Approval Status:",
                test_case["approval_status"]
            )

        print("\n" + "=" * 55)
        print("TEST CASE GENERATION SUMMARY")
        print("=" * 55)

        for key, value in result["summary"].items():

            print(
                key.replace("_", " ").title(),
                ":",
                value
            )

        print("\nSaved Report:", output_path)

        print(
            "Test Case Generation Status: SUCCESS"
        )

        print(
            "\nIMPORTANT: Generated test cases require "
            "human approval before execution."
        )

        return 0

    except Exception as error:

        print(
            "\nTest Case Generation Status: FAILED"
        )

        print("Error:", str(error))

        return 1


if __name__ == "__main__":
    raise SystemExit(main())