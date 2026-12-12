import argparse
import json
from pathlib import Path

from ai_engine.scan_preprocessor import ScanPreprocessor


def main():

    parser = argparse.ArgumentParser(
        description="BugPilot AI - Scan Preprocessor"
    )

    parser.add_argument(
        "--file",
        required=True,
        help="Path to the original scan report"
    )

    args = parser.parse_args()

    print("=" * 50)
    print("BUGPILOT AI - SCAN PREPROCESSOR")
    print("=" * 50)

    try:

        preprocessor = ScanPreprocessor()

        scan_data = preprocessor.load_scan_report(
            args.file
        )

        processed_data = preprocessor.preprocess(
            scan_data
        )

        output_path = preprocessor.save_processed_report(
            processed_data
        )

        original_size = Path(args.file).stat().st_size

        processed_size = output_path.stat().st_size

        reduction = (
            (original_size - processed_size)
            / original_size
        ) * 100 if original_size else 0

        print("\nPROCESSED WEBSITE INFORMATION")
        print("-" * 50)

        print(
            "Application:",
            processed_data["application_name"]
        )

        print(
            "Website:",
            processed_data["website_url"]
        )

        print(
            "Detected Elements:",
            processed_data["total_detected_elements"]
        )

        print(
            "Usable Elements:",
            processed_data["total_usable_elements"]
        )

        print("\nAI-READY WEBSITE CONTEXT")
        print("-" * 50)

        print(
            json.dumps(
                processed_data,
                indent=4,
                ensure_ascii=False
            )
        )

        print("\nPREPROCESSING SUMMARY")
        print("=" * 50)

        print("Original Size:", original_size, "bytes")
        print("Processed Size:", processed_size, "bytes")
        print(f"Size Reduction: {reduction:.2f}%")

        print("Processed Report:", output_path)

        print("\nPreprocessing Status: SUCCESS")

        return 0

    except Exception as error:

        print("\nPreprocessing Status: FAILED")
        print("Error:", str(error))

        return 1


if __name__ == "__main__":
    raise SystemExit(main())