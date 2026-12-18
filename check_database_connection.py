from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from database.postgres_connection import engine


def check_connection():

    print("=" * 60)
    print("BugPilot AI - PostgreSQL Connection Test")
    print("=" * 60)

    try:

        with engine.connect() as connection:

            result = connection.execute(
                text("""
                    SELECT
                        current_database(),
                        current_user
                """)
            ).one()

            print("\nDatabase connection successful!")
            print(f"Database Name : {result[0]}")
            print(f"Database User : {result[1]}")

            records = connection.execute(
                text("""
                    SELECT id, project_name, status
                    FROM connection_test
                    ORDER BY id
                """)
            ).mappings().all()

            print("\nRecords retrieved from PostgreSQL:")
            print("-" * 60)

            for record in records:

                print(
                    f"ID: {record['id']} | "
                    f"Project: {record['project_name']} | "
                    f"Status: {record['status']}"
                )

            print("-" * 60)
            print(f"Total Records: {len(records)}")

        print("\nDatabase test completed successfully.")

        return 0

    except SQLAlchemyError as error:

        print("\nDatabase test failed.")
        print(error)

        return 1

    finally:

        engine.dispose()


if __name__ == "__main__":

    raise SystemExit(check_connection())