from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from database.models.project import Project
from database.postgres_connection import SessionLocal


class ProjectRepository:

    def create_project(
        self,
        project_name,
        website_url,
        description=None
    ):

        project_name = project_name.strip()

        if not project_name:
            raise ValueError("Project name is required.")

        with SessionLocal() as db:

            project = Project(
                project_name=project_name,
                website_url=website_url,
                description=description,
                status="ACTIVE"
            )

            db.add(project)

            try:
                db.commit()

            except IntegrityError as error:
                db.rollback()
                raise ValueError(
                    "Project could not be created. "
                    "Check for duplicate names or invalid data."
                ) from error

            db.refresh(project)

            return project


    def get_all_projects(self):

        with SessionLocal() as db:

            statement = select(Project).order_by(Project.id)

            return list(db.scalars(statement).all())


    def get_project(self, project_id):

        with SessionLocal() as db:

            return db.get(Project, project_id)


    def update_project(
        self,
        project_id,
        description=None,
        status=None
    ):

        with SessionLocal() as db:

            project = db.get(Project, project_id)

            if project is None:
                raise ValueError("Project not found.")

            if description is not None:
                project.description = description

            if status is not None:

                allowed_statuses = [
                    "ACTIVE",
                    "INACTIVE",
                    "ARCHIVED"
                ]

                if status not in allowed_statuses:
                    raise ValueError("Invalid project status.")

                project.status = status

            db.commit()
            db.refresh(project)

            return project


    def archive_project(self, project_id):

        return self.update_project(
            project_id=project_id,
            status="ARCHIVED"
        )