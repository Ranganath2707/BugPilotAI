import json

from pathlib import Path
from copy import deepcopy
from datetime import datetime
from uuid import uuid4
from collections import Counter


class SeverityClassifier:

    VALID_SEVERITIES = {
        "Critical",
        "Major",
        "Minor",
        "Trivial",
        "Undetermined"
    }

    VALID_PRIORITIES = {
        "High",
        "Medium",
        "Low",
        "Undetermined"
    }

    VALID_ISSUE_TYPES = {
        "POTENTIAL_APPLICATION_DEFECT",
        "TEST_CASE_ISSUE",
        "AUTOMATION_ISSUE",
        "ENVIRONMENT_ISSUE",
        "NEEDS_INVESTIGATION"
    }

    def load_report(self, file_path):

        path = Path(file_path)

        if not path.is_file():

            raise FileNotFoundError(
                f"Defect report not found: {path}"
            )

        with open(path, "r", encoding="utf-8") as file:

            report = json.load(file)

        if not isinstance(report.get("defects"), list):

            raise ValueError("Invalid defect report")

        if not report.get("generation_id"):

            raise ValueError("Missing generation ID")

        return report

    def classify_defect(self, defect):

        result = deepcopy(defect)

        issue_type = defect.get("issue_type")

        ai_severity = defect.get(
            "severity", "Undetermined"
        )

        ai_priority = defect.get(
            "priority", "Undetermined"
        )

        severity = ai_severity

        priority = ai_priority

        reasons = []

        if issue_type not in self.VALID_ISSUE_TYPES:

            issue_type = "NEEDS_INVESTIGATION"

            reasons.append(
                "Unknown issue type requires investigation."
            )

        if severity not in self.VALID_SEVERITIES:

            severity = "Undetermined"

            reasons.append(
                "Invalid AI severity value."
            )

        if priority not in self.VALID_PRIORITIES:

            priority = "Undetermined"

            reasons.append(
                "Invalid AI priority value."
            )

        if issue_type == "POTENTIAL_APPLICATION_DEFECT":

            reasons.append(
                "AI severity is provisional until "
                "application impact is verified."
            )

            if severity == "Critical":

                reasons.append(
                    "Critical severity requires explicit "
                    "human verification of business impact."
                )

            if severity == "Undetermined":

                reasons.append(
                    "Insufficient evidence to determine "
                    "application severity."
                )

        else:

            severity = "Undetermined"

            reasons.append(
                "Application severity cannot be assigned "
                "to an unconfirmed non-application issue."
            )

        if issue_type == "TEST_CASE_ISSUE":

            reasons.append(
                "Review test data and expected results."
            )

        elif issue_type == "AUTOMATION_ISSUE":

            reasons.append(
                "Review automation scripts and locators."
            )

        elif issue_type == "ENVIRONMENT_ISSUE":

            reasons.append(
                "Review browser, server and network environment."
            )

        elif issue_type == "NEEDS_INVESTIGATION":

            priority = "Undetermined"

            reasons.append(
                "More information is required before "
                "assigning priority."
            )

        if not defect.get("evidence_available", False):

            reasons.append(
                "Screenshot evidence is unavailable."
            )

        result["issue_type"] = issue_type

        result["ai_suggested_severity"] = ai_severity

        result["ai_suggested_priority"] = ai_priority

        result["severity"] = severity

        result["priority"] = priority

        result["classification_changed"] = (
            severity != ai_severity
            or priority != ai_priority
            or issue_type != defect.get("issue_type")
        )

        result["classification_reasons"] = reasons

        result["classification_method"] = "AI_AND_RULE_BASED"

        result["classification_status"] = "PENDING_REVIEW"

        result["classified_at"] = (
            datetime.now().astimezone().isoformat()
        )

        result["defect_status"] = "UNCONFIRMED"

        result["requires_human_review"] = True

        return result

    def classify_report(self, report):

        classified_defects = [
            self.classify_defect(defect)
            for defect in report["defects"]
        ]

        severity_distribution = Counter(
            defect["severity"]
            for defect in classified_defects
        )

        priority_distribution = Counter(
            defect["priority"]
            for defect in classified_defects
        )

        issue_distribution = Counter(
            defect["issue_type"]
            for defect in classified_defects
        )

        changed = sum(
            defect["classification_changed"]
            for defect in classified_defects
        )

        return {
            "project_name": "BugPilot AI",

            "classification_id": (
                "CLASS_" + uuid4().hex.upper()
            ),

            "classified_at": (
                datetime.now().astimezone().isoformat()
            ),

            "source_generation_id": report["generation_id"],

            "source_analysis_id": report.get(
                "source_analysis_id"
            ),

            "source_execution_report": report.get(
                "source_execution_report"
            ),

            "summary": {
                "total_classified": len(classified_defects),

                "classifications_changed": changed,

                "classifications_unchanged": (
                    len(classified_defects) - changed
                ),

                "severity_distribution": dict(
                    severity_distribution
                ),

                "priority_distribution": dict(
                    priority_distribution
                ),

                "issue_distribution": dict(
                    issue_distribution
                ),

                "confirmed_defects": 0,

                "pending_human_review": len(
                    classified_defects
                )
            },

            "defects": classified_defects
        }

    def save_report(self, report):

        output_dir = Path("classified_defects")

        output_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        output_path = (
            output_dir /
            f"{report['classification_id']}_report.json"
        )

        with open(output_path, "w", encoding="utf-8") as file:

            json.dump(
                report,
                file,
                indent=4,
                ensure_ascii=False
            )

        return output_path