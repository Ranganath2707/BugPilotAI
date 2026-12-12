import sqlite3

from pathlib import Path
from contextlib import contextmanager


class DatabaseManager:

    def __init__(self, db_path="database/bugpilot.db"):

        self.db_path = Path(db_path)

        self.db_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

    def get_connection(self):

        connection = sqlite3.connect(
            self.db_path,
            timeout=10
        )

        connection.row_factory = sqlite3.Row

        connection.execute(
            "PRAGMA foreign_keys = ON"
        )

        return connection

    @contextmanager
    def transaction(self):

        connection = self.get_connection()

        try:

            yield connection

            connection.commit()

        except Exception:

            connection.rollback()

            raise

        finally:

            connection.close()

    def initialize_database(self):

        with self.transaction() as connection:

            connection.executescript("""
                CREATE TABLE IF NOT EXISTS defects (

                    defect_id TEXT PRIMARY KEY,

                    source_failure_id TEXT UNIQUE NOT NULL,

                    test_case_id TEXT NOT NULL,

                    title TEXT NOT NULL,

                    module TEXT,

                    description TEXT NOT NULL,

                    expected_result TEXT,

                    actual_result TEXT,

                    severity TEXT NOT NULL CHECK (
                        severity IN (
                            'Critical',
                            'Major',
                            'Minor',
                            'Trivial',
                            'Undetermined'
                        )
                    ),

                    priority TEXT NOT NULL CHECK (
                        priority IN (
                            'High',
                            'Medium',
                            'Low',
                            'Undetermined'
                        )
                    ),

                    issue_type TEXT NOT NULL,

                    failure_category TEXT,

                    possible_root_cause TEXT,

                    recommendation TEXT,

                    preconditions TEXT,

                    steps_to_reproduce TEXT,

                    status TEXT NOT NULL DEFAULT
                        'PENDING_REVIEW'
                        CHECK (
                            status IN (
                                'PENDING_REVIEW',
                                'NEW',
                                'REJECTED',
                                'ASSIGNED',
                                'IN_PROGRESS',
                                'FIXED',
                                'RETEST',
                                'REOPENED',
                                'CLOSED'
                            )
                        ),

                    assigned_to TEXT,

                    reviewed_by TEXT,

                    review_comments TEXT,

                    reviewed_at TEXT,

                    source_report_id TEXT,

                    original_draft_json TEXT,

                    created_at TEXT NOT NULL,

                    updated_at TEXT NOT NULL

                );

                CREATE TABLE IF NOT EXISTS defect_history (

                    history_id INTEGER PRIMARY KEY
                        AUTOINCREMENT,

                    defect_id TEXT NOT NULL,

                    old_status TEXT,

                    new_status TEXT NOT NULL,

                    action TEXT NOT NULL,

                    changed_by TEXT NOT NULL,

                    comments TEXT,

                    changed_at TEXT NOT NULL,

                    FOREIGN KEY (defect_id)
                        REFERENCES defects(defect_id)
                        ON DELETE RESTRICT

                );

                CREATE TABLE IF NOT EXISTS defect_evidence (

                    evidence_id TEXT PRIMARY KEY,

                    defect_id TEXT NOT NULL,

                    file_path TEXT,

                    original_path TEXT,

                    file_format TEXT,

                    file_size_bytes INTEGER,

                    width INTEGER,

                    height INTEGER,

                    sha256 TEXT,

                    evidence_status TEXT NOT NULL,

                    integrity_verified INTEGER
                        NOT NULL DEFAULT 0,

                    created_at TEXT NOT NULL,

                    FOREIGN KEY (defect_id)
                        REFERENCES defects(defect_id)
                        ON DELETE RESTRICT

                );

                CREATE INDEX IF NOT EXISTS
                    idx_defects_status
                    ON defects(status);

                CREATE INDEX IF NOT EXISTS
                    idx_defects_priority
                    ON defects(priority);

                CREATE INDEX IF NOT EXISTS
                    idx_defects_severity
                    ON defects(severity);

                CREATE INDEX IF NOT EXISTS
                    idx_defects_test_case
                    ON defects(test_case_id);

                CREATE INDEX IF NOT EXISTS
                    idx_history_defect
                    ON defect_history(defect_id);

                CREATE INDEX IF NOT EXISTS
                    idx_evidence_defect
                    ON defect_evidence(defect_id);
            """)

        print("Database initialized successfully")

        print("Database Path:", self.db_path.resolve())

    def get_tables(self):

        with self.transaction() as connection:

            rows = connection.execute("""
                SELECT name
                FROM sqlite_master
                WHERE type = 'table'
                AND name NOT LIKE 'sqlite_%'
                ORDER BY name
            """).fetchall()

        return [row["name"] for row in rows]

    def get_table_counts(self):

        counts = {}

        tables = [
            "defects",
            "defect_history",
            "defect_evidence"
        ]

        with self.transaction() as connection:

            for table in tables:

                row = connection.execute(
                    f"SELECT COUNT(*) AS total FROM {table}"
                ).fetchone()

                counts[table] = row["total"]

        return counts


if __name__ == "__main__":

    manager = DatabaseManager()

    manager.initialize_database()

    print("\nDATABASE TABLES")

    for table in manager.get_tables():

        print("-", table)

    print("\nTABLE RECORD COUNTS")

    for table, count in manager.get_table_counts().items():

        print(f"{table}: {count}")