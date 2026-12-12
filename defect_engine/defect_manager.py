import json

from pathlib import Path

from defect_engine.defect_repository import (
    DefectRepository
)


class DefectManager:

    def __init__(self):

        self.repository = DefectRepository()

        self.repository.db.initialize_database()

    def load_evidence_report(self, file_path):

        path = Path(file_path)

        if not path.is_file():

            raise FileNotFoundError(
                f"Evidence report not found: {path}"
            )

        with open(path, "r", encoding="utf-8") as file:

            report = json.load(file)

        if not report.get("evidence_report_id"):

            raise ValueError("Missing evidence report ID")

        if not isinstance(report.get("defects"), list):

            raise ValueError("Invalid evidence report")

        return report

    def import_report(self, file_path):

        report = self.load_evidence_report(file_path)

        summary = {
            "total_drafts": len(report["defects"]),
            "imported": 0,
            "duplicates": 0,
            "errors": 0,
            "error_details": []
        }

        for defect in report["defects"]:

            try:

                result = self.repository.import_defect(
                    defect,
                    report["evidence_report_id"]
                )

                if result["status"] == "IMPORTED":

                    summary["imported"] += 1

                    print(
                        "Imported:",
                        result["defect_id"]
                    )

                elif result["status"] == "DUPLICATE":

                    summary["duplicates"] += 1

                    print(
                        "Duplicate skipped:",
                        result["defect_id"]
                    )

            except Exception as error:

                summary["errors"] += 1

                summary["error_details"].append({
                    "defect_id": defect.get("defect_id"),
                    "error": str(error)
                })

        return summary

    def list_defects(
        self,
        status=None,
        severity=None,
        priority=None,
        search=None
    ):

        return self.repository.list_defects(
            status=status,
            severity=severity,
            priority=priority,
            search=search
        )

    def get_defect_details(self, defect_id):

        defect = self.repository.get_defect(
            defect_id
        )

        if not defect:

            raise ValueError(
                f"Defect not found: {defect_id}"
            )

        defect["preconditions"] = json.loads(
            defect["preconditions"] or "[]"
        )

        defect["steps_to_reproduce"] = json.loads(
            defect["steps_to_reproduce"] or "[]"
        )

        defect.pop("original_draft_json", None)

        defect["history"] = self.repository.get_history(
            defect_id
        )

        defect["evidence"] = self.repository.get_evidence(
            defect_id
        )

        return defect

    def review_defect(
        self, defect_id, decision, reviewer, comments
    ):

        return self.repository.review_defect(
            defect_id,
            decision,
            reviewer,
            comments
        )

    def assign_defect(
        self, defect_id, developer, changed_by
    ):

        return self.repository.assign_defect(
            defect_id,
            developer,
            changed_by
        )

    def update_status(
        self, defect_id, new_status, changed_by, comments
    ):

        return self.repository.update_status(
            defect_id,
            new_status,
            changed_by,
            comments
        )

    def get_history(self, defect_id):

        if not self.repository.get_defect(defect_id):

            raise ValueError(
                f"Defect not found: {defect_id}"
            )

        return self.repository.get_history(defect_id)

    def get_statistics(self):

        return self.repository.get_statistics()