import json
import re

from pathlib import Path

from scanner.website_scanner import WebsiteScanner
from scanner.scan_reporter import ScanReporter

from backend.app.schemas.scanner import ALLOWED_SCAN_URLS

from database.repositories.scan_repository import (
    ScanRepository
)


class ScannerService:

    def __init__(self):

        self.report_dir = Path("scan_results")

        self.reporter = ScanReporter(
            output_dir=self.report_dir
        )

        self.repository = ScanRepository()

    def scan_website(
        self,
        url,
        headless=True,
        project_id=None
    ):

        if url not in ALLOWED_SCAN_URLS:

            raise ValueError(
                "Website is not approved for scanning."
            )

        if project_id is not None:

            self.repository.validate_scan_project(
                project_id,
                url
            )

        scanner = WebsiteScanner(
            headless=headless
        )

        result = scanner.scan(url)

        if result["current_url"] not in ALLOWED_SCAN_URLS:

            raise ValueError(
                "Website redirected to an unsupported URL."
            )

        if project_id is not None:

            self.repository.validate_scan_project(
                project_id,
                result["current_url"]
            )

        saved_report = self.reporter.save_report(
            result
        )

        database_status = "NOT_REQUESTED"

        if project_id is not None:

            scan_report = self.load_report(
                saved_report["report_path"]
            )

            database_result = self.repository.save_scan(
                project_id=project_id,
                scan_report=scan_report
            )

            database_status = database_result["status"]

        return {
            "success": True,
            "message": "Website scanned successfully.",
            "scan_id": saved_report["scan_id"],
            "website_url": result["current_url"],
            "page_title": result["page_title"],
            "summary": saved_report["summary"],
            "report_file": saved_report["report_path"],
            "project_id": project_id,
            "database_status": database_status
        }

    def load_report(self, file_path):

        with open(
            file_path,
            "r",
            encoding="utf-8"
        ) as file:

            return json.load(file)

    def list_reports(self):

        reports = []

        files = sorted(
            self.report_dir.glob("*.json"),
            key=lambda file: file.stat().st_mtime,
            reverse=True
        )

        for file in files:

            try:

                report = self.load_report(file)

                website = report["website_data"]

                reports.append({
                    "scan_id": report["scan_id"],
                    "scan_date": report["scan_date"],
                    "website_url": website["current_url"],
                    "page_title": website["page_title"],
                    "summary": report["scan_summary"],
                    "report_file": str(file)
                })

            except (
                OSError,
                ValueError,
                KeyError,
                TypeError
            ):

                continue

        return {
            "success": True,
            "total_reports": len(reports),
            "reports": reports
        }

    def get_report(self, scan_id):

        if not re.fullmatch(
            r"SCAN_[A-F0-9]{32}",
            scan_id
        ):

            raise ValueError("Invalid scan ID.")

        for file in self.report_dir.glob(
            f"*_{scan_id}.json"
        ):

            report = self.load_report(file)

            if report.get("scan_id") == scan_id:

                return report

        raise FileNotFoundError(
            "Scan report not found."
        )