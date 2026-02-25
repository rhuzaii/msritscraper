"""
Database connection and query helpers using psycopg2.
All schema creation (DDL) lives here.
"""

import logging
import psycopg2
import psycopg2.extras
from app.config import DB_HOST, DB_PORT, DB_NAME, DB_USER, DB_PASSWORD

logger = logging.getLogger(__name__)


def get_connection():
    """Return a new psycopg2 connection."""
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD,
    )


def init_db():
    """Create tables if they don't exist."""
    ddl = """
    CREATE TABLE IF NOT EXISTS teachers (
        id SERIAL PRIMARY KEY,
        name VARCHAR(255) NOT NULL,
        email VARCHAR(255) UNIQUE NOT NULL,
        portal_username VARCHAR(255) NOT NULL,
        portal_password_encrypted TEXT NOT NULL,
        created_at TIMESTAMPTZ DEFAULT NOW()
    );

    CREATE TABLE IF NOT EXISTS students (
        id SERIAL PRIMARY KEY,
        teacher_id INTEGER REFERENCES teachers(id) ON DELETE CASCADE,
        name VARCHAR(255) NOT NULL,
        usn VARCHAR(50) NOT NULL,
        semester VARCHAR(20),
        registration_status VARCHAR(50),
        backlogs_status VARCHAR(50),
        created_at TIMESTAMPTZ DEFAULT NOW(),
        UNIQUE (teacher_id, usn)
    );

    CREATE TABLE IF NOT EXISTS attendance_records (
        id SERIAL PRIMARY KEY,
        student_id INTEGER REFERENCES students(id) ON DELETE CASCADE,
        subject_name VARCHAR(255) NOT NULL,
        course_type VARCHAR(100),
        attendance_percentage NUMERIC(5,2),
        total_classes INTEGER,
        attended_classes INTEGER,
        cie_max_marks INTEGER,
        cie_obtained_marks INTEGER,
        scraped_at TIMESTAMPTZ DEFAULT NOW()
    );
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(ddl)
        conn.commit()
    logger.info("Database initialized successfully.")


# ─── Teachers ────────────────────────────────────────────────────────────────

def get_all_teachers() -> list[dict]:
    with get_connection() as conn:
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute("SELECT * FROM teachers ORDER BY id;")
            return [dict(row) for row in cur.fetchall()]


def upsert_teacher(name: str, email: str, portal_username: str, portal_password_encrypted: str) -> int:
    sql = """
    INSERT INTO teachers (name, email, portal_username, portal_password_encrypted)
    VALUES (%s, %s, %s, %s)
    ON CONFLICT (email) DO UPDATE
        SET portal_password_encrypted = EXCLUDED.portal_password_encrypted
    RETURNING id;
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, (name, email, portal_username, portal_password_encrypted))
            teacher_id = cur.fetchone()[0]
        conn.commit()
    return teacher_id


# ─── Students ─────────────────────────────────────────────────────────────────

def upsert_student(
    teacher_id: int,
    name: str,
    usn: str,
    semester: str,
    registration_status: str,
    backlogs_status: str,
) -> int:
    sql = """
    INSERT INTO students (teacher_id, name, usn, semester, registration_status, backlogs_status)
    VALUES (%s, %s, %s, %s, %s, %s)
    ON CONFLICT (teacher_id, usn) DO UPDATE
        SET name = EXCLUDED.name,
            semester = EXCLUDED.semester,
            registration_status = EXCLUDED.registration_status,
            backlogs_status = EXCLUDED.backlogs_status
    RETURNING id;
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, (teacher_id, name, usn, semester, registration_status, backlogs_status))
            student_id = cur.fetchone()[0]
        conn.commit()
    return student_id


# ─── Attendance ───────────────────────────────────────────────────────────────

def insert_attendance_records(student_id: int, records: list[dict]):
    """
    records: list of {subject_name, attendance_percentage, total_classes, attended_classes}
    Deletes today's existing records for the student before inserting to avoid duplicates.
    """
    delete_sql = """
    DELETE FROM attendance_records
    WHERE student_id = %s
      AND scraped_at::date = CURRENT_DATE;
    """
    insert_sql = """
    INSERT INTO attendance_records
        (student_id, subject_name, course_type, attendance_percentage,
         total_classes, attended_classes, cie_max_marks, cie_obtained_marks)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s);
    """
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(delete_sql, (student_id,))
            for rec in records:
                cur.execute(insert_sql, (
                    student_id,
                    rec["subject_name"],
                    rec.get("course_type"),
                    rec.get("attendance_percentage"),
                    rec.get("total_classes"),
                    rec.get("attended_classes"),
                    rec.get("cie_max_marks"),
                    rec.get("cie_obtained_marks"),
                ))
        conn.commit()