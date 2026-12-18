from alembic.config import Config
from alembic import command
from alembic.migration import MigrationContext
from alembic.autogenerate import compare_metadata

from database.postgres_connection import engine
from database.models import Base


def include_object(obj, name, type_, reflected, compare_to):

    return not (
        type_ == "table"
        and name == "connection_test"
    )


def main():

    with engine.connect() as connection:

        database_name = connection.exec_driver_sql(
            "SELECT current_database()"
        ).scalar()

        print("Database:", database_name)

        if database_name != "bugpilot_ai":

            raise RuntimeError("Incorrect database target.")

        context = MigrationContext.configure(
            connection,
            opts={
                "compare_type": True,
                "compare_server_default": True,
                "include_object": include_object
            }
        )

        current_revision = context.get_current_revision()

        print("Current revision:", current_revision)

        differences = compare_metadata(
            context,
            Base.metadata
        )

        print("Schema differences:", differences)

        if differences:

            raise RuntimeError(
                "Schema mismatch. Stamping cancelled."
            )

        if current_revision == "b7779f0a124a":

            print("Database is already stamped.")
            return

        if current_revision is not None:

            raise RuntimeError(
                "Unexpected existing migration revision."
            )

    confirmation = input(
        "Confirm backup completed and stamp database? (yes/no): "
    )

    if confirmation.strip().lower() != "yes":

        print("Operation cancelled.")
        return

    command.stamp(
        Config("alembic.ini"),
        "b7779f0a124a"
    )

    print("Database baseline established successfully.")


if __name__ == "__main__":

    main()