from app.database import get_db

def get_low_attendance():
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT usn, name, subject_code, subject_name, attendance_percent
        FROM attendance
        WHERE attendance_percent < 75
    """)

    data = cursor.fetchall()

    result = []
    for row in data:
        result.append({
            "usn": row[0],
            "name": row[1],
            "subject_code": row[2],
            "subject_name": row[3],
            "attendance_percent": row[4]
        })

    cursor.close()
    conn.close()

    return result