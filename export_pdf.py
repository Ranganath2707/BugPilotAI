import argparse

from export_engine.pdf_exporter import PDFExporter


def main():

    parser = argparse.ArgumentParser(
        description="BugPilot AI - PDF Report Generator"
    )

    parser.add_argument(
        "--execution",
        required=True,
        help="Path to execution JSON report"
    )

    args = parser.parse_args()

    print("=" * 65)
    print("BUGPILOT AI - PDF REPORT GENERATOR")
    print("=" * 65)

    try:

        exporter = PDFExporter()

        output_path = exporter.export(
            execution_file=args.execution
        )

        print("\nREPORT SECTIONS")

        print("1. Cover Page")
        print("2. Executive Summary")
        print("3. Execution Analysis")
        print("4. Detailed Test Results")
        print("5. Defect Analysis")
        print("6. Screenshot Evidence")
        print("7. Conclusion and Recommendations")

        print("\nSaved Report:", output_path)

        print("PDF Export Status: SUCCESS")

        return 0

    except Exception as error:

        print("PDF Export Failed:", str(error))

        return 1


if __name__ == "__main__":

    raise SystemExit(main())