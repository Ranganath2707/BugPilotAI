import argparse

from export_engine.excel_exporter import ExcelExporter


def main():

    parser = argparse.ArgumentParser(
        description="BugPilot AI - Excel Report Generator"
    )

    parser.add_argument(
        "--scenarios",
        required=True
    )

    parser.add_argument(
        "--test-cases",
        required=True
    )

    parser.add_argument(
        "--execution",
        required=True
    )

    args = parser.parse_args()

    print("=" * 65)
    print("BUGPILOT AI - EXCEL REPORT GENERATOR")
    print("=" * 65)

    try:

        exporter = ExcelExporter()

        output_path = exporter.export(
            scenario_file=args.scenarios,
            test_case_file=args.test_cases,
            execution_file=args.execution
        )

        print("\nGENERATED WORKSHEETS")

        print("1. Dashboard")
        print("2. Test Scenarios")
        print("3. Test Cases")
        print("4. Execution Results")
        print("5. Defect Report")
        print("6. Evidence")

        print("\nSaved Report:", output_path)

        print("Excel Export Status: SUCCESS")

        return 0

    except Exception as error:

        print("Excel Export Failed:", str(error))

        return 1


if __name__ == "__main__":

    raise SystemExit(main())