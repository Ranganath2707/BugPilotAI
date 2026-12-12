import json
import hashlib
import shutil

from pathlib import Path
from datetime import datetime
from uuid import uuid4
from copy import deepcopy
from collections import Counter

from PIL import Image


class EvidenceManager:

    def __init__(self):

        self.screenshot_dir = Path("screenshots").resolve()

        self.evidence_dir = Path("defect_evidence").resolve()

        self.evidence_dir.mkdir(
            parents=True,
            exist_ok=True
        )

    def load_report(self, file_path):

        path = Path(file_path)

        if not path.is_file():

            raise FileNotFoundError(
                f"Classification report not found: {path}"
            )

        with open(path, "r", encoding="utf-8") as file:

            report = json.load(file)

        if not isinstance(report.get("defects"), list):

            raise ValueError("Invalid classification report")

        if not report.get("classification_id"):

            raise ValueError("Missing classification ID")

        return report

    def calculate_hash(self, file_path):

        sha256 = hashlib.sha256()

        with open(file_path, "rb") as file:

            for block in iter(
                lambda: file.read(65536),
                b""
            ):

                sha256.update(block)

        return sha256.hexdigest()

    def extract_metadata(self, file_path):

        path = Path(file_path)

        with Image.open(path) as image:

            image.verify()

        with Image.open(path) as image:

            image.load()

            width, height = image.size

            image_format = image.format

            color_mode = image.mode

        file_size = path.stat().st_size

        return {
            "file_name": path.name,
            "file_format": image_format,
            "width": width,
            "height": height,
            "color_mode": color_mode,
            "file_size_bytes": file_size,
            "file_size_kb": round(
                file_size / 1024, 2
            ),
            "sha256": self.calculate_hash(path)
        }

    def process_evidence(self, defect):

        result = deepcopy(defect)

        screenshot = defect.get("screenshot_path")

        result["evidence_available"] = False

        result["evidence"] = {
            "evidence_status": "MISSING",
            "original_path": screenshot
        }

        if not screenshot:

            result["evidence"]["message"] = (
                "No screenshot path provided"
            )

            return result

        try:

            source_path = Path(screenshot).resolve()

            if not source_path.is_relative_to(
                self.screenshot_dir
            ):

                raise ValueError(
                    "Screenshot is outside the allowed directory"
                )

            if not source_path.is_file():

                result["evidence"]["message"] = (
                    "Screenshot file does not exist"
                )

                return result

            metadata = self.extract_metadata(
                source_path
            )

            if metadata["file_format"] != "PNG":

                raise ValueError(
                    "Only PNG screenshots are supported"
                )

            evidence_id = (
                "EVD_" + uuid4().hex[:12].upper()
            )

            defect_id = str(
                defect.get("defect_id", "UNKNOWN")
            )

            safe_defect_id = "".join(
                char for char in defect_id
                if char.isalnum() or char in "_-"
            )[:80] or "UNKNOWN"

            destination_dir = (
                self.evidence_dir / safe_defect_id
            ).resolve()

            if not destination_dir.is_relative_to(
                self.evidence_dir
            ):

                raise ValueError(
                    "Invalid evidence destination"
                )

            destination_dir.mkdir(
                parents=True,
                exist_ok=True
            )

            destination_path = (
                destination_dir /
                f"{evidence_id}.png"
            )

            shutil.copy2(
                source_path,
                destination_path
            )

            copied_hash = self.calculate_hash(
                destination_path
            )

            integrity_verified = (
                metadata["sha256"] == copied_hash
            )

            if not integrity_verified:

                destination_path.unlink(
                    missing_ok=True
                )

                raise ValueError(
                    "Screenshot integrity verification failed"
                )

            result["evidence_available"] = True

            result["evidence"] = {
                "evidence_id": evidence_id,
                "evidence_status": "VERIFIED",
                "evidence_type": "SCREENSHOT",
                "original_path": screenshot,
                "stored_path": str(
                    destination_path.relative_to(
                        Path.cwd().resolve()
                    )
                ),
                "verified_at": (
                    datetime.now()
                    .astimezone()
                    .isoformat()
                ),
                "integrity_verified": True,
                "metadata": metadata
            }

        except Exception as error:

            result["evidence"] = {
                "evidence_status": "INVALID",
                "original_path": screenshot,
                "message": str(error)
            }

        return result

    def generate_report(self, report):

        processed_defects = []

        for defect in report["defects"]:

            processed = self.process_evidence(
                defect
            )

            processed_defects.append(processed)

        distribution = Counter(
            defect["evidence"]["evidence_status"]
            for defect in processed_defects
        )

        total = len(processed_defects)

        verified = distribution.get(
            "VERIFIED", 0
        )

        return {
            "project_name": "BugPilot AI",

            "evidence_report_id": (
                "EVR_" + uuid4().hex.upper()
            ),

            "generated_at": (
                datetime.now()
                .astimezone()
                .isoformat()
            ),

            "source_classification_id": (
                report["classification_id"]
            ),

            "source_generation_id": report.get(
                "source_generation_id"
            ),

            "source_analysis_id": report.get(
                "source_analysis_id"
            ),

            "source_execution_report": report.get(
                "source_execution_report"
            ),

            "summary": {
                "total_defect_drafts": total,

                "verified_evidence": verified,

                "missing_evidence": distribution.get(
                    "MISSING", 0
                ),

                "invalid_evidence": distribution.get(
                    "INVALID", 0
                ),

                "evidence_coverage_percentage": round(
                    verified / total * 100, 2
                ) if total else 0,

                "total_evidence_size_bytes": sum(
                    defect["evidence"]
                    .get("metadata", {})
                    .get("file_size_bytes", 0)

                    for defect in processed_defects
                )
            },

            "defects": processed_defects
        }

    def save_report(self, report):

        output_dir = Path("evidence_reports")

        output_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        output_path = (
            output_dir /
            f"{report['evidence_report_id']}_report.json"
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