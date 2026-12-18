from sqlalchemy import text, inspect


# -----------------------------------
# TC_DB_CONNECTION_001
# Verify correct testing database
# -----------------------------------

def test_database_connection(test_engine):

    with test_engine.connect() as connection:

        database_name = connection.execute(
            text("SELECT current_database()")
        ).scalar_one()

    assert database_name == "bugpilot_test"


# -----------------------------------
# TC_DB_CONNECTION_002
# Verify required database tables
# -----------------------------------

def test_required_tables(test_engine):

    inspector = inspect(test_engine)

    actual_tables = set(
        inspector.get_table_names(
            schema="public"
        )
    )

    expected_tables = {
        "projects",
        "website_scans",
        "test_scenarios",
        "test_cases",
        "test_executions",
        "execution_results",
        "defects",
        "defect_history",
        "evidence"
    }

    assert expected_tables.issubset(
        actual_tables
    )