from sqlalchemy import select

from database.postgres_connection import SessionLocal
from database.models.test_execution import TestExecution


def resolve_execution_project(execution):

    execution_id = execution.get("execution_id")
    reported_project_id = execution.get("project_id")

    if not isinstance(execution_id, str) or not execution_id:
        raise ValueError("Missing execution ID")

    with SessionLocal() as db:
        project_id = db.execute(
            select(TestExecution.project_id).where(
                TestExecution.execution_id == execution_id
            )
        ).scalar_one_or_none()

    if project_id is None:

        if reported_project_id is not None:
            raise ValueError(
                "Execution ownership could not be verified"
            )

        # Legacy execution without database ownership.
        return None

    if reported_project_id is not None:

        if (
            type(reported_project_id) is not int
            or reported_project_id != project_id
        ):
            raise ValueError(
                "Execution project ownership mismatch"
            )

    return project_id
