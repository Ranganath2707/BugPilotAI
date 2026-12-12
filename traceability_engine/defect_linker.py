import json
from pathlib import Path

from defect_engine.defect_repository import DefectRepository


class DefectLinker:

    def __init__(self):

        self.repository = DefectRepository()

        self.repository.db.initialize_database()

    @staticmethod
    def normalize_path(value):

        if not value:
            return None

        return Path(value).resolve()

    def find_linked_defects(self, test_case):

        case_id = test_case["test_case_id"]

        execution_report = self.normalize_path(
            test_case.get("execution_report")
        )

        if execution_report is None:
            return []

        linked_defects = []

        for defect in self.repository.list_defects():

            if defect.get("test_case_id") != case_id:
                continue

            full_record = self.repository.get_defect(
                defect["defect_id"]
            )

            try:

                original_draft = json.loads(
                    full_record.get(
                        "original_draft_json"
                    ) or "{}"
                )

            except (TypeError, ValueError):

                continue

            source_report = self.normalize_path(
                original_draft.get(
                    "source_execution_report"
                )
            )

            if source_report != execution_report:
                continue

            linked_defects.append({
                "defect_id": defect["defect_id"],
                "title": defect.get("title"),
                "severity": defect.get("severity"),
                "priority": defect.get("priority"),
                "issue_type": defect.get("issue_type"),
                "status": defect.get("status"),
                "evidence": self.repository.get_evidence(
                    defect["defect_id"]
                )
            })

        return linked_defects

    def enrich_report(self, report):

        linked_defect_ids = set()

        confirmed_defect_ids = set()

        requirements_with_defects = 0

        for requirement in report[
            "traceability_matrix"
        ]:

            requirement_defects = set()

            for test_case in requirement[
                "linked_test_cases"
            ]:

                defects = self.find_linked_defects(
                    test_case
                )

                test_case["linked_defects"] = defects

                for defect in defects:

                    defect_id = defect["defect_id"]

                    linked_defect_ids.add(defect_id)

                    requirement_defects.add(defect_id)

                    if (
                        defect.get("issue_type")
                        == "POTENTIAL_APPLICATION_DEFECT"
                        and defect.get("status") not in [
                            "PENDING_REVIEW",
                            "REJECTED"
                        ]
                    ):

                        confirmed_defect_ids.add(
                            defect_id
                        )

            requirement["linked_defect_ids"] = sorted(
                requirement_defects
            )

            requirement["linked_defect_count"] = len(
                requirement_defects
            )

            if requirement_defects:

                requirements_with_defects += 1

        report["summary"].update({
            "linked_defects": len(
                linked_defect_ids
            ),
            "confirmed_linked_defects": len(
                confirmed_defect_ids
            ),
            "requirements_with_linked_defects":
                requirements_with_defects
        })

        return report