
import argparse
import json

from scanner.website_scanner import WebsiteScanner
from scanner.scan_reporter import ScanReporter


def main():

    parser = argparse.ArgumentParser(
        description="BugPilot AI - Website Scanner"
    )

    parser.add_argument(
        "--url",
        required=True,
        help="Authorized website URL to scan"
    )

    parser.add_argument(
        "--headed",
        action="store_true",
        help="Run with a visible browser"
    )

    args = parser.parse_args()

    scanner = WebsiteScanner(
        headless=not args.headed
    )

    reporter = ScanReporter()

    print("=" * 50)
    print("BUGPILOT AI - WEBSITE SCANNER")
    print("=" * 50)

    try:

        result = scanner.scan(args.url)

    except Exception as error:

        print("Website scan failed:", error)

        return 1

    # Website Information

    print("\nWEBSITE INFORMATION")
    print("-" * 50)

    print("Page Title:", result["page_title"])
    print("Requested URL:", result["requested_url"])
    print("Current URL:", result["current_url"])
    print("HTTP Status:", result["http_status"])

    # Element Counts

    print("\nELEMENT COUNTS")
    print("-" * 50)

    for element, count in result[
        "element_counts"
    ].items():

        print(
            element.replace("_", " ").title(),
            ":",
            count
        )

    # Detected Elements

    print("\nDETECTED ELEMENTS")
    print("=" * 50)

    for element in result["elements"]:

        print("\nElement ID:", element["element_id"])
        print("Category:", element["category"])
        print("HTML Tag:", element["tag"])
        print("ID:", element["id"])
        print("Name:", element["name"])
        print("Type:", element["type"])
        print("Placeholder:", element["placeholder"])
        print("Text:", element["text"])
        print("Label:", element["label"])
        print("Required:", element["required"])
        print("Visible:", element["visible"])
        print("Enabled:", element["enabled"])
        print("Data Test:", element["data_test"])

        # Locator Information

        print(
            "Primary Locator:",
            element["primary_locator"]
        )

        print(
            "Locator Strategy:",
            element["locator_strategy"]
        )

        print(
            "Locator Valid:",
            element["locator_valid"]
        )

        print(
            "Alternative Locators:",
            element["alternative_locators"]
        )

        # Validation Attributes

        print("\nValidation Attributes:")

        validation = element["validation"]

        for key, value in validation.items():

            if value not in (None, "", []):

                print(
                    " ",
                    key.replace("_", " ").title(),
                    ":",
                    value
                )

        print("-" * 50)

    print(
        "\nTotal Detected Elements:",
        result["total_elements"]
    )

    # Detected Forms

    print("\nDETECTED FORMS")
    print("=" * 50)

    for form in result["forms"]:

        print(
            "\nForm Reference:",
            form["form_reference"]
        )

        print("Form ID:", form["id"])
        print("Form Name:", form["name"])
        print("Method:", form["method"])

        print(
            "Total Controls:",
            form["total_controls"]
        )

        print(
            "Required Fields:",
            form["required_fields"]
        )

        print(
            "Browser Validation Disabled:",
            form["no_validate"]
        )

        print("\nForm Fields:")

        for field in form["fields"]:

            print(
                "  Tag:", field["tag"],
                "| ID:", field["id"],
                "| Name:", field["name"],
                "| Type:", field["type"],
                "| Required:", field["required"]
            )

        print("-" * 50)

    print("Total Forms:", result["total_forms"])

    # Structured JSON Scan Result

    print("\nSTRUCTURED SCAN RESULT")
    print("-" * 50)

    print(
        json.dumps(
            result,
            indent=4,
            ensure_ascii=False
        )
    )

    # Generate and Save Scan Report

    try:

        report = reporter.save_report(result)

    except Exception as error:

        print("Report generation failed:", error)

        return 1

    summary = report["summary"]

    print("\n" + "=" * 50)
    print("BUGPILOT AI - SCAN SUMMARY")
    print("=" * 50)

    print("Scan ID:", report["scan_id"])

    for key, value in summary.items():

        print(
            key.replace("_", " ").title(),
            ":",
            value
        )

    print("\n" + "=" * 50)
    print("SCAN REPORT GENERATED")
    print("=" * 50)

    print("Report Path:", report["report_path"])

    print("\nWebsite scanning completed.")

    return 0


if __name__ == "__main__":

    raise SystemExit(main())
