import sqlite3
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
DATABASE_DIR = APP_DIR / "database"
DATABASE_DIR.mkdir(exist_ok=True)
DB_PATH = DATABASE_DIR / "hr_database.db"


def column_exists(conn: sqlite3.Connection, table_name: str, column_name: str) -> bool:
    cursor = conn.execute(f"PRAGMA table_info({table_name})")
    return any(row[1] == column_name for row in cursor.fetchall())


def migrate_database():
    if not DB_PATH.exists():
        raise FileNotFoundError(f"Database not found at {DB_PATH}. Check your backup first.")

    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute("PRAGMA foreign_keys = ON")

        # 1. Create organization master table
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS organizations (
                organization_id INTEGER PRIMARY KEY AUTOINCREMENT,
                organization_name TEXT NOT NULL UNIQUE,
                industry TEXT NOT NULL,
                location TEXT,
                email TEXT,
                status TEXT DEFAULT 'Active',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        # 2. Insert default Legacy Organization (ID = 1) if missing
        conn.execute(
            """
            INSERT OR IGNORE INTO organizations (
                organization_id,
                organization_name,
                industry,
                location,
                email,
                status
            )
            VALUES (
                1,
                'Legacy Organization',
                'General',
                'Not Specified',
                NULL,
                'Active'
            )
            """
        )

        # 3. Add organization_id column to employees if it does not exist yet
        if not column_exists(conn, "employees", "organization_id"):
            conn.execute(
                """
                ALTER TABLE employees
                ADD COLUMN organization_id INTEGER REFERENCES organizations(organization_id)
                """
            )

        # 4. Backfill existing employees without an organization_id to Legacy Organization (1)
        conn.execute(
            """
            UPDATE employees
            SET organization_id = 1
            WHERE organization_id IS NULL
            """
        )

        conn.commit()

        emp_count = conn.execute("SELECT COUNT(*) FROM employees").fetchone()[0]
        org_count = conn.execute("SELECT COUNT(*) FROM organizations").fetchone()[0]

        print("Database migration completed successfully!")
        print(f"Existing employee records preserved: {emp_count}")
        print(f"Organizations available: {org_count}")
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    migrate_database()