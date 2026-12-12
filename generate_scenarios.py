import argparse

from ai_engine.scenario_generator import ScenarioGenerator


def main():

    parser = argparse.ArgumentParser(
        description="BugPilot AI - Scenario Generator"
    )

    parser.add_argument(
        "--file",
        required=True,
        help="Processed website scan report"
    )

    parser.add_argument(
        "--requirements",
        default="",
        help="Additional application requirements"
    )

    parser.add_argument(
        "--count",
        type=int,
        default=15,
        help="Maximum number of scenarios"
    )

    parser.add_argument(
        "--allow-ai",
        action="store_true",
        help="Confirm permission to send data to Gemini"
    )

    args = parser.parse_args()

    print("=" * 50)
    print("BUGPILOT AI - AI SCENARIO GENERATOR")
    print("=" * 50)

    if not args.allow_ai:

        print(
            "Review the scan for sensitive information "
            "before sending it to Gemini."
        )

        print(
            "Use --allow-ai after reviewing the data."
        )

        return 1

    try:

        generator = ScenarioGenerator()

        context = generator.load_website_context(
            args.file
        )

        print("Application:", context["application_name"])
        print("AI Model:", generator.ai.model)
        print("Requested Scenarios:", args.count)

        result = generator.generate(
            website_context=context,
            requirements=args.requirements,
            max_scenarios=args.count
        )

        output_path = generator.save_scenarios(
            result
        )

        print("\nAI GENERATED TEST SCENARIOS")
        print("=" * 50)

        for scenario in result["test_scenarios"]:

            print(
                "\nScenario ID:",
                scenario["scenario_id"]
            )

            print("Title:", scenario["title"])

            print(
                "Description:",
                scenario["description"]
            )

            print("Type:", scenario["type"])

            print(
                "Technique:",
                scenario["technique"]
            )

            print("Priority:", scenario["priority"])

            print(
                "Related Elements:",
                scenario["related_elements"]
            )

            print(
                "Expected Behavior:",
                scenario["expected_behavior"]
            )

            print(
                "Requires Review:",
                scenario["requires_review"]
            )

            print(
                "Approval:",
                scenario["approval_status"]
            )

            print("-" * 50)

        print("\nSCENARIO GENERATION SUMMARY")
        print("=" * 50)

        for key, value in result["summary"].items():

            print(
                key.replace("_", " ").title(),
                ":",
                value
            )

        print("\nSaved Report:", output_path)

        print(
            "Scenario Generation Status: SUCCESS"
        )

        return 0

    except Exception as error:

        print(
            "\nScenario Generation Status: FAILED"
        )

        print("Error:", str(error))

        return 1


if __name__ == "__main__":
    raise SystemExit(main())