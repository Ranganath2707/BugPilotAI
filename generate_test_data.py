import argparse

from ai_engine.test_data_generator import TestDataGenerator


def main():

    parser = argparse.ArgumentParser(
        description="BugPilot AI - Intelligent Test Data Generator"
    )

    parser.add_argument(
        "--scan",
        required=True
    )

    args = parser.parse_args()

    print("=" * 55)
    print("BUGPILOT AI - INTELLIGENT TEST DATA GENERATOR")
    print("=" * 55)

    try:

        generator = TestDataGenerator()

        context = generator.load_json(args.scan)

        report = generator.generate(context)

        output_path = generator.save_report(report)

        print(
            "\nApplication:",
            report["application_name"]
        )

        for field in report["fields"]:

            print("\n" + "=" * 55)

            print("Element ID:", field["element_id"])
            print("Locator:", field["locator"])
            print("Field Type:", field["field_type"])

            print(
                "Validation Rules:",
                field["validation_rules"]
            )

            print("\nGENERATED TEST DATA")

            for index, candidate in enumerate(
                field["test_data"],
                start=1
            ):

                print(f"\nCandidate {index}")

                print("Value:", repr(candidate["value"]))

                print(
                    "Expected Valid:",
                    candidate["expected_valid"]
                )

                print(
                    "Technique:",
                    candidate["technique"]
                )

                print(
                    "Description:",
                    candidate["description"]
                )

                if candidate.get("review_note"):

                    print(
                        "Review Note:",
                        candidate["review_note"]
                    )

        print("\nTEST DATA GENERATION SUMMARY")
        print("=" * 55)

        for key, value in report["summary"].items():

            print(
                key.replace("_", " ").title(),
                ":",
                value
            )

        print("\nSaved Report:", output_path)

        print("Test Data Generation Status: SUCCESS")

        return 0

    except Exception as error:

        print("Test Data Generation Status: FAILED")

        print("Error:", str(error))

        return 1


if __name__ == "__main__":
    raise SystemExit(main())