from sqlalchemy import inspect

from database.postgres_connection import engine
from database.models import Base


def initialize_database():

    print("=" * 60)
    print("BugPilot AI - PostgreSQL Initialization")
    print("=" * 60)

    try:

        Base.metadata.create_all(bind=engine)

        inspector = inspect(engine)

        tables = inspector.get_table_names(
            schema="public"
        )

        print("\nDatabase initialization successful.")

        print("\nAvailable Tables:")

        for table in tables:
            print(f" - {table}")

        print(f"\nTotal Tables: {len(tables)}")

    finally:

        engine.dispose()


if __name__ == "__main__":

    initialize_database()