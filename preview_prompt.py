import argparse
import json
from pathlib import Path

from ai_engine.prompt_builder import PromptBuilder


def main():

    parser = argparse.ArgumentParser(
        description="BugPilot AI - Prompt Preview"
    )

    parser.add_argument(
        "--file",
        required=True,
        help="Path to processed scan report"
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
        help="Maximum number of test scenarios"
    )

    args = parser.parse_args()

    try:

        with open(
            args.file,
            "r",
            encoding="utf-8"
        ) as file:

            website_context = json.load(file)

        builder = PromptBuilder()

        prompt = builder.build_scenario_prompt(
            website_context=website_context,
            requirements=args.requirements,
            max_scenarios=args.count
        )

        output_dir = Path("generated_prompts")

        output_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        output_path = (
            output_dir / "scenario_prompt.txt"
        )

        output_path.write_text(
            prompt,
            encoding="utf-8"
        )

        print("=" * 50)
        print("BUGPILOT AI - PROMPT PREVIEW")
        print("=" * 50)

        print(prompt)

        print("=" * 50)
        print("PROMPT GENERATION SUMMARY")
        print("=" * 50)

        print(
            "Application:",
            website_context["application_name"]
        )

        print(
            "Website Elements:",
            website_context["total_usable_elements"]
        )

        print(
            "Requested Maximum Scenarios:",
            args.count
        )

        print("Prompt Characters:", len(prompt))

        print("Saved Prompt:", output_path)

        print("Prompt Generation Status: SUCCESS")

        return 0

    except Exception as error:

        print("Prompt Generation Status: FAILED")
        print("Error:", str(error))

        return 1


if __name__ == "__main__":
    raise SystemExit(main())