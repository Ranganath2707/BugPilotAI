from sqlalchemy import create_engine, inspect, text

from database.postgres_connection import engine
from database.models import Base


def initialize_test_database():

    test_url = engine.url.set(
        database="bugpilot_test"
    )

    test_engine = create_engine(
        test_url,
        pool_pre_ping=True,
        connect_args={"connect_timeout": 5}
    )

    try:

        with test_engine.connect() as connection:

            database_name = connection.execute(
                text("SELECT current_database()")
            ).scalar_one()

            print("Connected database:", database_name)

            if database_name != "bugpilot_test":

                raise RuntimeError(
                    "Safety check failed: Incorrect database."
                )

        Base.metadata.create_all(bind=test_engine)

        inspector = inspect(test_engine)

        tables = inspector.get_table_names(
            schema="public"
        )

        print("\nTesting database initialized successfully.")
        print("Total tables:", len(tables))

        print("\nAvailable tables:")

        for index, table in enumerate(
            sorted(tables), start=1
        ):

            print(f"{index}. {table}")

    finally:

        test_engine.dispose()


if __name__ == "__main__":

    initialize_test_database()