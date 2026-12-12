import argparse
import json

from defect_engine.evidence_manager import (
    EvidenceManager
)


def main():

    parser = argparse.ArgumentParser(
        description="BugPilot AI - Evidence Manager"
    )

    parser.add_argument(
        "--file",
        required=True,
        help="Path to classified defect report"
    )

    args = parser.parse_args()

    print("=" * 65)
    print("BUGPILOT AI - SCREENSHOT EVIDENCE MANAGER")
    print("=" * 65)

    try:

        manager = EvidenceManager()

        report = manager.load_report(
            args.file
        )

        evidence_report = manager.generate_report(
            report
        )

        evidence_report[
            "source_classification_report"
        ] = args.file

        output_path = manager.save_report(
            evidence_report
        )

        for defect in evidence_report["defects"]:

            evidence = defect["evidence"]

            print("\n" + "=" * 65)

            print(
                "Defect ID:",
                defect["defect_id"]
            )

            print(
                "Test Case ID:",
                defect["test_case_id"]
            )

            print(
                "Title:",
                defect["title"]
            )

            print(
                "Evidence Status:",
                evidence["evidence_status"]
            )

            if evidence["evidence_status"] == "VERIFIED":

                metadata = evidence["metadata"]

                print(
                    "Evidence ID:",
                    evidence["evidence_id"]
                )

                print(
                    "Image Format:",
                    metadata["file_format"]
                )

                print(
                    "Dimensions:",
                    f"{metadata['width']} x "
                    f"{metadata['height']}"
                )

                print(
                    "File Size:",
                    metadata["file_size_kb"],
                    "KB"
                )

                print(
                    "SHA-256:",
                    metadata["sha256"]
                )

                print(
                    "Integrity Verified:",
                    evidence["integrity_verified"]
                )

                print(
                    "Stored Path:",
                    evidence["stored_path"]
                )

            else:

                print(
                    "Reason:",
                    evidence.get("message")
                )

        print("\n" + "=" * 65)
        print("EVIDENCE MANAGEMENT SUMMARY")
        print("=" * 65)

        print(
            json.dumps(
                evidence_report["summary"],
                indent=4
            )
        )

        print("\nSaved Report:", output_path)

        print("Evidence Report Generation: SUCCESS")

        return 0

    except Exception as error:

        print("Evidence Management Status: FAILED")

        print("Error:", str(error))

        return 1


if __name__ == "__main__":

    raise SystemExit(main())