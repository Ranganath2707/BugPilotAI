import json

from database.repositories.defect_repository import (
    DefectRepository
)


class DefectAdapter:

    def __init__(self):

        self.repository = DefectRepository()

    @staticmethod
    def normalize_defect(record):

        data = record.get("defect_data") or {}

        original = data.get("parsed_original_draft", {})

        if not isinstance(original, dict):
            original = {}

        result = {
            **original,
            **data,
            **record
        }

        result["test_case_id"] = record.get(
            "external_test_case_id"
        )

        result["original_draft_json"] = json.dumps(
            original or data,
            ensure_ascii=False
        )

        for field in [
            "preconditions",
            "steps_to_reproduce"
        ]:

            value = result.get(field, [])

            if isinstance(value, str):

                try:
                    value = json.loads(value)

                except (TypeError, ValueError):
                    value = []

            result[field] = (
                value if isinstance(value, list) else []
            )

        result.pop("defect_data", None)
        result.pop("parsed_original_draft", None)

        return result

    def list_defects(
        self,
        status=None,
        severity=None,
        priority=None,
        search=None,
        project_id=None
    ):

        records = self.repository.list_defects(
            status=status,
            severity=severity,
            priority=priority,
            search=search,
            project_id=project_id
        )

        return [
            self.normalize_defect(record)
            for record in records
        ]

    def get_defect(self, defect_id):

        record = self.repository.get_defect(
            defect_id
        )

        return self.normalize_defect(record)

    def get_history(self, defect_id):

        records = self.repository.get_history(
            defect_id
        )

        return [
            {
                **record,
                "history_id": record["id"],
                "defect_id": defect_id
            }
            for record in records
        ]

    def get_evidence(self, defect_id):

        records = self.repository.get_evidence(
            defect_id
        )

        defect = self.get_defect(defect_id)

        original_evidence = defect.get("evidence") or {}

        if not isinstance(original_evidence, dict):
            original_evidence = {}

        return [
            {
                **record,
                "defect_id": defect_id,
                "original_path": (
                    original_evidence.get("original_path")
                    if original_evidence.get("evidence_id")
                    == record.get("evidence_id")
                    else None
                )
            }
            for record in records
        ]

    def get_defect_details(self, defect_id):

        defect = self.get_defect(defect_id)

        defect.pop("original_draft_json", None)

        defect["history"] = self.get_history(
            defect_id
        )

        defect["evidence"] = self.get_evidence(
            defect_id
        )

        return defect

    def get_statistics(self, project_id=None):

        return self.repository.get_statistics(
            project_id=project_id
        )

    def import_report(self, project_id, report):

        return self.repository.import_report(
            project_id=project_id,
            report=report
        )

    def review_defect(
        self,
        defect_id,
        decision,
        reviewer,
        comments
    ):

        return self.repository.review_defect(
            defect_id,
            decision,
            reviewer,
            comments
        )

    def assign_defect(
        self,
        defect_id,
        developer,
        changed_by
    ):

        return self.repository.assign_defect(
            defect_id,
            developer,
            changed_by
        )

    def update_status(
        self,
        defect_id,
        new_status,
        changed_by,
        comments
    ):

        return self.repository.update_status(
            defect_id,
            new_status,
            changed_by,
            comments
        )