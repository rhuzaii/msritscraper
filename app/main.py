"""
Entry point for the MSRIT Staff Attendance Scraper.

Flow:
  1. Initialize DB
  2. Fetch all teachers from DB
  3. For each teacher: decrypt password → scrape → store results
"""

import logging
import sys

from app.db import init_db, get_all_teachers, upsert_student, insert_attendance_records
from app.encryption import decrypt_password
from app.scraper import scrape_teacher
from app.models import PortalNotReachableError, LoginFailedException

# ─── Logging Setup ────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("scraper.log", encoding="utf-8"),
    ],
)
logger = logging.getLogger(__name__)


def run():
    logger.info("========== MSRIT Attendance Scraper Started ==========")

    # 1. Initialize schema
    try:
        init_db()
    except Exception as e:
        logger.error("DB initialization failed: %s", e)
        sys.exit(1)

    # 2. Fetch teachers
    teachers = get_all_teachers()
    if not teachers:
        logger.warning("No teachers found in DB. Add teachers first via upsert_teacher().")
        return

    logger.info("Found %d teacher(s) to process.", len(teachers))

    total_students_processed = 0
    total_errors = 0

    # 3. Sequential scrape per teacher
    for teacher in teachers:
        try:
            # Decrypt password (never log this)
            teacher["_plain_password"] = decrypt_password(teacher["portal_password_encrypted"])
        except Exception as e:
            logger.error("Cannot decrypt password for teacher '%s': %s", teacher["name"], e)
            total_errors += 1
            continue

        try:
            students = scrape_teacher(teacher)

            # 4. Persist students and their attendance
            for student in students:
                try:
                    student_id = upsert_student(
                        teacher_id=teacher["id"],
                        name=student["name"],
                        usn=student["usn"],
                        semester=student["semester"],
                        registration_status=student["registration_status"],
                        backlogs_status=student["backlogs_status"],
                    )
                    insert_attendance_records(student_id, student["attendance"])
                    total_students_processed += 1

                except Exception as e:
                    logger.error("DB error for student %s: %s", student.get("usn"), e)
                    total_errors += 1

        except PortalNotReachableError as e:
            logger.error("Portal unreachable for teacher '%s': %s", teacher["name"], e)
            logger.error("Ensure the machine is connected to the college LAN or VPN.")
            total_errors += 1

        except LoginFailedException as e:
            logger.error("Login failed for teacher '%s': %s", teacher["name"], e)
            total_errors += 1

        except Exception as e:
            logger.error("Unhandled error for teacher '%s': %s", teacher["name"], e)
            total_errors += 1

    logger.info("========== Scraping Complete ==========")
    logger.info("Students processed : %d", total_students_processed)
    logger.info("Errors             : %d", total_errors)


if __name__ == "__main__":
    run()
