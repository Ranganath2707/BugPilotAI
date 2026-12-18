from sqlalchemy import select

from database.postgres_connection import SessionLocal

from database.models import Project, WebsiteScan


class ScanRepository:

    @staticmethod
    def validate_project(db, project_id, website_url):

        project = db.get(Project, project_id)

        if project is None:
            raise ValueError("Project not found.")

        if project.status != "ACTIVE":
            raise ValueError("Project must be active.")

        if project.website_url != website_url:
            raise ValueError("Project website URL mismatch.")

        return project

    def validate_scan_project(self, project_id, website_url):

        with SessionLocal() as db:

            self.validate_project(
                db,
                project_id,
                website_url
            )

    def save_scan(self, project_id, scan_report):

        scan_id = scan_report["scan_id"]

        website_data = scan_report["website_data"]

        website_url = website_data["current_url"]

        with SessionLocal.begin() as db:

            self.validate_project(
                db,
                project_id,
                website_url
            )

            existing = db.scalar(
                select(WebsiteScan).where(
                    WebsiteScan.scan_id == scan_id
                )
            )

            if existing is not None:

                if existing.project_id != project_id:
                    raise ValueError(
                        "Scan belongs to another project."
                    )

                if existing.scan_data != scan_report:
                    raise ValueError(
                        "Existing scan content mismatch."
                    )

                return {
                    "status": "DUPLICATE",
                    "scan_id": scan_id,
                    "project_id": project_id
                }

            scan = WebsiteScan(
                scan_id=scan_id,
                project_id=project_id,
                website_url=website_url,
                page_title=website_data.get("page_title"),
                total_elements=website_data.get(
                    "total_elements", 0
                ),
                scan_data=scan_report
            )

            db.add(scan)

            db.flush()

            return {
                "status": "SAVED",
                "scan_id": scan_id,
                "project_id": project_id
            }