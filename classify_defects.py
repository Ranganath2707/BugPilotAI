import argparse
import json

from defect_engine.severity_classifier import (
    SeverityClassifier
)


def main():

    parser = argparse.ArgumentParser(
        description="BugPilot AI - Severity and Priority Classifier"
    )

    parser.add_argument(
        "--file",
        required=True,
        help="Path to AI-generated defect report"
    )

    args = parser.parse_args()

    print("=" * 65)
    print("BUGPILOT AI - INTELLIGENT DEFECT CLASSIFIER")
    print("=" * 65)

    try:

        classifier = SeverityClassifier()

        report = classifier.load_report(args.file)

        classified_report = classifier.classify_report(
            report
        )

        classified_report["source_defect_report"] = args.file

        output_path = classifier.save_report(
            classified_report
        )

        for defect in classified_report["defects"]:

            print("\n" + "=" * 65)

            print("Defect ID:", defect["defect_id"])

            print("Test Case ID:", defect["test_case_id"])

            print("Title:", defect["title"])

            print("Issue Type:", defect["issue_type"])

            print("\nAI SUGGESTED CLASSIFICATION")

            print(
                "Severity:",
                defect["ai_suggested_severity"]
            )

            print(
                "Priority:",
                defect["ai_suggested_priority"]
            )

            print("\nVALIDATED CLASSIFICATION")

            print("Severity:", defect["severity"])

            print("Priority:", defect["priority"])

            print(
                "Classification Changed:",
                defect["classification_changed"]
            )

            print("\nCLASSIFICATION REASONS")

            for reason in defect["classification_reasons"]:

                print("-", reason)

            print(
                "\nClassification Status:",
                defect["classification_status"]
            )

        print("\n" + "=" * 65)
        print("CLASSIFICATION SUMMARY")
        print("=" * 65)

        print(
            json.dumps(
                classified_report["summary"],
                indent=4
            )
        )

        print("\nSaved Report:", output_path)

        print("Classification Status: SUCCESS")

        return 0

    except Exception as error:

        print("Classification Status: FAILED")

        print("Error:", str(error))

        return 1


if __name__ == "__main__":

    raise SystemExit(main())