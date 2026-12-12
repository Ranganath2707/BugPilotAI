import json

from pathlib import Path
from datetime import datetime
from decimal import Decimal
from uuid import uuid4


class TestDataGenerator:

    def load_json(self, file_path):

        with open(file_path, "r", encoding="utf-8") as file:
            return json.load(file)

    def create_candidate(
        self,
        value,
        expected_valid,
        technique,
        description
    ):

        return {
            "value": str(value),
            "expected_valid": expected_valid,
            "technique": technique,
            "description": description
        }

    def generate_numeric_boundaries(self, rules):

        candidates = []

        minimum = rules.get("min_value")
        maximum = rules.get("max_value")

        # This initial implementation supports integer ranges.
        step = rules.get("step")

        if step not in (None, "", "1", 1):
            return candidates

        if minimum is None or maximum is None:
            return candidates

        minimum = Decimal(str(minimum))
        maximum = Decimal(str(maximum))

        if minimum != int(minimum):
            return candidates

        if maximum != int(maximum):
            return candidates

        minimum = int(minimum)
        maximum = int(maximum)

        if minimum > maximum:
            return candidates

        boundary_values = sorted({
            minimum - 1,
            minimum,
            minimum + 1,
            maximum - 1,
            maximum,
            maximum + 1
        })

        for value in boundary_values:

            valid = minimum <= value <= maximum

            candidates.append(
                self.create_candidate(
                    value,
                    valid,
                    "Boundary Value Analysis",
                    f"Verify numeric boundary value {value}"
                )
            )

        return candidates

    def generate_length_boundaries(self, rules):

        candidates = []

        minimum = rules.get("min_length")
        maximum = rules.get("max_length")

        lengths = set()

        if minimum is not None:

            minimum = int(minimum)

            lengths.update([
                minimum - 1,
                minimum,
                minimum + 1
            ])

        if maximum is not None:

            maximum = int(maximum)

            lengths.update([
                maximum - 1,
                maximum,
                maximum + 1
            ])

        for length in sorted(lengths):

            if length < 0 or length > 10000:
                continue

            valid = True

            if minimum is not None and length < minimum:
                valid = False

            if maximum is not None and length > maximum:
                valid = False

            candidate = self.create_candidate(
                "A" * length,
                valid,
                "Boundary Value Analysis",
                f"Verify input length of {length} characters"
            )

            candidate["input_length"] = length

            if maximum is not None and length > maximum:

                candidate["review_note"] = (
                    "Browser may truncate input at maxlength. "
                    "Verify the actual accepted value."
                )

            if length == 0:

                candidate["review_note"] = (
                    "Empty input validity also depends "
                    "on the required constraint."
                )

            candidates.append(candidate)

        return candidates

    def generate_numeric_partitions(self, rules):

        minimum = rules.get("min_value")
        maximum = rules.get("max_value")

        if minimum is None or maximum is None:
            return []

        if rules.get("step") not in (None, "", "1", 1):
            return []

        minimum = Decimal(str(minimum))
        maximum = Decimal(str(maximum))

        if minimum != int(minimum):
            return []

        if maximum != int(maximum):
            return []

        minimum = int(minimum)
        maximum = int(maximum)

        if minimum > maximum:
            return []

        midpoint = (minimum + maximum) // 2

        return [
            self.create_candidate(
                minimum - 5,
                False,
                "Equivalence Partitioning",
                "Invalid lower partition"
            ),
            self.create_candidate(
                midpoint,
                True,
                "Equivalence Partitioning",
                "Valid numeric partition"
            ),
            self.create_candidate(
                maximum + 5,
                False,
                "Equivalence Partitioning",
                "Invalid upper partition"
            )
        ]

    def generate_email_partitions(self):

        return [
            self.create_candidate(
                "student@example.com",
                True,
                "Equivalence Partitioning",
                "Valid email format"
            ),
            self.create_candidate(
                "studentexample.com",
                False,
                "Equivalence Partitioning",
                "Email without @ symbol"
            ),
            self.create_candidate(
                "student@",
                False,
                "Equivalence Partitioning",
                "Email without domain"
            ),
            self.create_candidate(
                "@example.com",
                False,
                "Equivalence Partitioning",
                "Email without username"
            )
        ]

    def generate(self, context):

        fields = []

        for element in context["elements"]:

            rules = element.get("validation_rules", {})

            element_type = element.get("type", "")

            candidates = []

            if element_type == "number":

                candidates.extend(
                    self.generate_numeric_boundaries(rules)
                )

                candidates.extend(
                    self.generate_numeric_partitions(rules)
                )

            if element_type in (
                "text", "password", "search", "tel"
            ):

                candidates.extend(
                    self.generate_length_boundaries(rules)
                )

            if element_type == "email":

                candidates.extend(
                    self.generate_email_partitions()
                )

            if element.get("required") and element_type in (
                "text", "email", "number",
                "password", "search", "tel"
            ):

                candidates.append(
                    self.create_candidate(
                        "",
                        False,
                        "Equivalence Partitioning",
                        "Required field left empty"
                    )
                )

            if candidates:

                fields.append({
                    "element_id": element["element_id"],
                    "locator": element.get("locator"),
                    "field_type": element_type,
                    "validation_rules": rules,
                    "test_data": candidates
                })

        total_candidates = sum(
            len(field["test_data"])
            for field in fields
        )

        bva_count = sum(
            candidate["technique"] ==
            "Boundary Value Analysis"
            for field in fields
            for candidate in field["test_data"]
        )

        ep_count = total_candidates - bva_count

        return {
            "project_name": "BugPilot AI",

            "generation_id": (
                "TDGEN_" + uuid4().hex.upper()
            ),

            "application_name":
                context["application_name"],

            "source_scan_id":
                context["source_scan_id"],

            "generated_at":
                datetime.now().astimezone().isoformat(),

            "review_status": "PENDING",

            "summary": {
                "total_fields": len(fields),
                "total_test_data": total_candidates,
                "boundary_value_cases": bva_count,
                "equivalence_partition_cases": ep_count
            },

            "fields": fields
        }

    def save_report(self, report):

        output_dir = Path("generated_test_data")

        output_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        output_path = output_dir / (
            f"{report['generation_id']}_test_data.json"
        )

        with open(
            output_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                report,
                file,
                indent=4,
                ensure_ascii=False
            )

        return output_path