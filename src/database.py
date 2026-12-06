
import sqlite3
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "storage" / "study_abroad.db"


def connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def initialize_database():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS profiles (
                id INTEGER PRIMARY KEY,
                data TEXT NOT NULL,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS roadmaps (
                id INTEGER PRIMARY KEY,
                data TEXT NOT NULL,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS applications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                scholarship TEXT NOT NULL,
                university TEXT,
                deadline TEXT,
                status TEXT NOT NULL,
                notes TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)


def save_profile(profile):
    with connect() as conn:
        conn.execute("""
            INSERT INTO profiles (id, data)
            VALUES (1, ?)
            ON CONFLICT(id) DO UPDATE SET
            data = excluded.data,
            updated_at = CURRENT_TIMESTAMP
        """, (json.dumps(profile),))


def load_profile():
    with connect() as conn:
        row = conn.execute(
            "SELECT data FROM profiles WHERE id=1"
        ).fetchone()

    return json.loads(row[0]) if row else {}


def save_roadmap(roadmap):
    with connect() as conn:
        conn.execute("""
            INSERT INTO roadmaps (id, data)
            VALUES (1, ?)
            ON CONFLICT(id) DO UPDATE SET
            data = excluded.data,
            updated_at = CURRENT_TIMESTAMP
        """, (json.dumps(roadmap),))


def load_roadmap():
    with connect() as conn:
        row = conn.execute(
            "SELECT data FROM roadmaps WHERE id=1"
        ).fetchone()

    return json.loads(row[0]) if row else {}


def add_application(scholarship, university, deadline, status, notes):
    with connect() as conn:
        conn.execute("""
            INSERT INTO applications
            (scholarship, university, deadline, status, notes)
            VALUES (?, ?, ?, ?, ?)
        """, (scholarship, university, deadline, status, notes))


def get_applications():
    with connect() as conn:
        return conn.execute("""
            SELECT id, scholarship, university, deadline,
                   status, notes, created_at
            FROM applications ORDER BY id DESC
        """).fetchall()


def update_application(application_id, status):
    with connect() as conn:
        conn.execute("""
            UPDATE applications
            SET status=?
            WHERE id=?
        """, (status, application_id))


def delete_application(application_id):
    with connect() as conn:
        conn.execute(
            "DELETE FROM applications WHERE id=?",
            (application_id,)
        )


initialize_database()

print("Database initialized successfully.")
