import pytest

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from database.postgres_connection import engine
from database.models import Base

import database.repositories.defect_repository as defect_module
from uuid import uuid4

from database.models import (
    Project,
    TestExecution,
    ExecutionResult
)


# -----------------------------------
# TEST DATABASE ENGINE
# -----------------------------------

@pytest.fixture(scope="session")
def test_engine():

    test_url = engine.url.set(
        database="bugpilot_test"
    )

    testing_engine = create_engine(
        test_url,
        pool_pre_ping=True,
        connect_args={"connect_timeout": 5}
    )

    try:

        with testing_engine.connect() as connection:

            database_name = connection.execute(
                text("SELECT current_database()")
            ).scalar_one()

            if database_name != "bugpilot_test":

                raise RuntimeError(
                    "Safety check failed: Incorrect database."
                )

        Base.metadata.create_all(
            bind=testing_engine
        )

        yield testing_engine

    finally:

        testing_engine.dispose()


# -----------------------------------
# TEST DATABASE SESSION
# -----------------------------------

@pytest.fixture
def test_session_factory(test_engine):

    connection = test_engine.connect()

    transaction = connection.begin()

    TestingSessionLocal = sessionmaker(
        bind=connection,
        autoflush=False,
        expire_on_commit=False,
        join_transaction_mode="create_savepoint"
    )

    try:

        yield TestingSessionLocal

    finally:

        try:

            if transaction.is_active:
                transaction.rollback()

        finally:

            connection.close()


# -----------------------------------
# DEFECT REPOSITORY FIXTURE
# -----------------------------------

@pytest.fixture
def defect_repository(
    test_session_factory,
    monkeypatch
):

    monkeypatch.setattr(
        defect_module,
        "SessionLocal",
        test_session_factory
    )

    return defect_module.DefectRepository()
@pytest.fixture
def sample_data(test_session_factory):

    unique_id = uuid4().hex.upper()

    with test_session_factory.begin() as db:

        project = Project(
            project_name=f"Test Project {unique_id}",
            description="Automated integration testing",
            website_url="http://127.0.0.1:8000/registration.html",
            status="ACTIVE"
        )

        db.add(project)
        db.flush()

        execution = TestExecution(
            execution_id=f"EXEC_{unique_id}",
            project_id=project.id,
            status="COMPLETED",
            total_test_cases=1,
            passed=0,
            failed=1,
            errors=0,
            pass_percentage=0,
            duration_seconds=1.0,
            execution_data={}
        )

        db.add(execution)
        db.flush()

        result = ExecutionResult(
            execution_id=execution.id,
            external_test_case_id="TC_TEST_001",
            scenario="Validate registration",
            expected_result="Registration successful",
            actual_result="Registration failed",
            status="FAIL",
            duration_seconds=1.0,
            result_data={}
        )

        db.add(result)
        db.flush()

        project_id = project.id
        execution_id = execution.execution_id

    defect = {
        "defect_id": "DEF_" + uuid4().hex[:12].upper(),
        "source_failure_id": "FAIL_" + uuid4().hex[:12].upper(),
        "test_case_id": "TC_TEST_001",
        "title": "Synthetic registration defect",
        "description": "Defect created for automated testing",
        "severity": "Major",
        "priority": "High",
        "issue_type": "POTENTIAL_APPLICATION_DEFECT",
        "expected_result": "Registration successful",
        "actual_result": "Registration failed",
        "evidence": {
            "evidence_id": "EVD_" + uuid4().hex[:12].upper(),
            "evidence_status": "MISSING",
            "integrity_verified": False,
            "metadata": {}
        }
    }

    return {
        "project_id": project_id,
        "execution_id": execution_id,
        "source_report_id": "EVR_" + unique_id,
        "defect": defect
    }