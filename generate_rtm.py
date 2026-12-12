import argparse

from traceability_engine.rtm_generator import RTMGenerator
from traceability_engine.defect_linker import DefectLinker

def main():

    parser = argparse.ArgumentParser(
        description="BugPilot AI - RTM Generator"
    )

    parser.add_argument(
        "--requirements",
        required=True
    )

    parser.add_argument(
        "--mapping",
        required=True
    )

    parser.add_argument(
        "--test-cases",
        nargs="+",
        required=True
    )

    parser.add_argument(
        "--execution",
        nargs="*",
        default=[]
    )

    args = parser.parse_args()

    print("=" * 65)
    print("BUGPILOT AI - REQUIREMENTS TRACEABILITY MATRIX")
    print("=" * 65)

    try:

        generator = RTMGenerator()

        report = generator.generate(
            requirements_file=args.requirements,
            mapping_file=args.mapping,
            test_case_files=args.test_cases,
            execution_files=args.execution
        )
        linker = DefectLinker()

        report = linker.enrich_report(report)

        print("\nREQUIREMENT TRACEABILITY\n")

        for row in report["traceability_matrix"]:

            print(
                row["requirement_id"],
                "|",
                row["title"],
                "|",
                row["requirement_status"]
            )

        print("\nRTM SUMMARY\n")

        for key, value in report["summary"].items():

            print(
                key.replace("_", " ").title(),
                ":",
                value
            )

        json_path = generator.export_json(report)

        excel_path = generator.export_excel(report)

        print("\nGenerated Reports")

        print("JSON:", json_path)

        print("Excel:", excel_path)

        print("\nRTM Generation Status: SUCCESS")

        return 0

    except Exception as error:

        print("RTM Generation Failed:", str(error))

        return 1


if __name__ == "__main__":

    raise SystemExit(main())