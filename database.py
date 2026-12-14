import json
import sqlite3
from pathlib import Path

if os.environ.get("VERCEL"):
    DB_PATH = Path("/tmp") / "resume_analyzer.db"
else:
    DB_PATH = Path(__file__).resolve().parent / "resume_analyzer.db"

def get_connection():
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS analyses (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                job_title TEXT NOT NULL,
                filename TEXT NOT NULL,
                score INTEGER NOT NULL,
                matched_count INTEGER NOT NULL,
                missing_count INTEGER NOT NULL,
                report_json TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        connection.commit()


def save_analysis(job_title, filename, score, matched_count, missing_count, report):
    with get_connection() as connection:
        cursor = connection.execute("""
            INSERT INTO analyses
            (job_title, filename, score, matched_count, missing_count, report_json)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (job_title, filename, score, matched_count, missing_count, json.dumps(report)))
        connection.commit()
        return cursor.lastrowid


def get_analysis(analysis_id):
    with get_connection() as connection:
        row = connection.execute("SELECT * FROM analyses WHERE id = ?", (analysis_id,)).fetchone()
    if not row:
        return None
    record = dict(row)
    record["report"] = json.loads(record.pop("report_json"))
    return record


def get_recent_analyses(limit=10):
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT id, job_title, filename, score, matched_count, missing_count, created_at "
            "FROM analyses ORDER BY id DESC LIMIT ?", (limit,)
        ).fetchall()
    return [dict(row) for row in rows]
