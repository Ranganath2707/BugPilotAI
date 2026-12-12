import argparse

from ai_engine.coverage_analyzer import CoverageAnalyzer


def main():

    parser = argparse.ArgumentParser(
        description="BugPilot AI - Test Coverage Analyzer"
    )

    parser.add_argument(
        "--scenarios",
        required=True
    )

    parser.add_argument(
        "--test-cases",
        required=True
    )

    args = parser.parse_args()

    print("=" * 55)
    print("BUGPILOT AI - TEST COVERAGE ANALYZER")
    print("=" * 55)

    try:

        analyzer = CoverageAnalyzer()

        scenario_data = analyzer.load_json(
            args.scenarios
        )

        case_data = analyzer.load_json(
            args.test_cases
        )

        report = analyzer.analyze(
            scenario_data,
            case_data
        )

        output_path = analyzer.save_report(
            report
        )

        print(
            "\nApplication:",
            report["application_name"]
        )

        print("\nCOVERAGE SUMMARY")
        print("-" * 55)

        for key, value in report["summary"].items():

            print(
                key.replace("_", " ").title(),
                ":",
                value
            )

        print("\nPOSITIVE AND NEGATIVE SCENARIO COVERAGE")
        print("-" * 55)

        for test_type, data in report[
            "scenario_type_coverage"
        ].items():

            print(f"\n{test_type}:")

            for key, value in data.items():

                print(
                    key.replace("_", " ").title(),
                    ":",
                    value
                )

        print("\nPRIORITY DISTRIBUTION")
        print("-" * 55)

        for key, value in report[
            "priority_distribution"
        ].items():

            print(key, ":", value)

        print("\nTESTING TECHNIQUES")
        print("-" * 55)

        for key, value in report[
            "technique_distribution"
        ].items():

            print(key, ":", value)

        print("\nUNCOVERED SCENARIOS")
        print("-" * 55)

        if not report["uncovered_scenarios"]:

            print("All scenarios are covered.")

        for scenario in report[
            "uncovered_scenarios"
        ]:

            print(
                scenario["scenario_id"],
                "-",
                scenario["title"]
            )

        print("\nAPPROVAL STATUS")
        print("-" * 55)

        for key, value in report[
            "approval_distribution"
        ].items():

            print(key, ":", value)

        print("\nRECOMMENDATIONS")
        print("-" * 55)

        for index, recommendation in enumerate(
            report["recommendations"],
            start=1
        ):

            print(f"{index}. {recommendation}")

        print("\nSaved Report:", output_path)

        print("Coverage Analysis Status: SUCCESS")

        return 0

    except Exception as error:

        print("Coverage Analysis Status: FAILED")
        print("Error:", str(error))

        return 1


if __name__ == "__main__":
    raise SystemExit(main())