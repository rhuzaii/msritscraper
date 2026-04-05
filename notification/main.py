from fastapi import FastAPI
import requests
import smtplib
from email.mime.text import MIMEText
import os
from dotenv import load_dotenv

# 🔹 Load env variables
load_dotenv()

EMAIL_USER = os.getenv("EMAIL_USER")
EMAIL_PASS = os.getenv("EMAIL_PASS")

app = FastAPI()

BACKEND_URL = "http://127.0.0.1:8000"


# 🔹 Email function
def send_email(to_email, subject, body):
    try:
        msg = MIMEText(body)
        msg["Subject"] = subject
        msg["From"] = EMAIL_USER
        msg["To"] = to_email

        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(EMAIL_USER, EMAIL_PASS)
            server.send_message(msg)

        print("✅ Email sent successfully!")

    except Exception as e:
        print("❌ EMAIL ERROR:", str(e))


# 🔹 Home route
@app.get("/")
def home():
    return {"message": "Notification service running"}


# 🔹 MANUAL (single student)
@app.post("/notify/manual/{usn}")
def notify_single_student(usn: str):
    response = requests.get(f"{BACKEND_URL}/attendance/risk")
    students = response.json()

    print("RAW DATA:", students)

    if not isinstance(students, list):
        return {"error": "Invalid backend data"}

    # filter matching student
    student_data = [s for s in students if s.get("usn") == usn]

    if not student_data:
        return {"error": f"No student found with USN {usn}"}

    for student in student_data:
        print(f"Sending alert to {student['name']} ({student['usn']})")

        send_email(
            to_email=EMAIL_USER,  # replace later with student["email"]
            subject="Low Attendance Alert",
            body=f"""
Hello {student['name']},

Your attendance in {student['subject_name']} is {student['attendance_percent']}%.

Please improve your attendance.

Regards,
MSRIT
"""
        )

    return {
        "message": f"Notification sent for {usn}",
        "count": len(student_data)
    }


# 🔹 AUTOMATIC (ALL students)
@app.post("/notify/all")
def notify_all_students():
    response = requests.get(f"{BACKEND_URL}/attendance/risk")
    students = response.json()

    print("RAW DATA:", students)

    if not isinstance(students, list):
        return {"error": "Invalid backend data"}

    count = 0

    for student in students:
        print(f"Sending alert to {student['name']} ({student['usn']})")

        send_email(
            to_email=EMAIL_USER,  # later replace with student["email"]
            subject="Low Attendance Alert",
            body=f"""
Hello {student['name']},

Your attendance in {student['subject_name']} is {student['attendance_percent']}%.

Please improve your attendance.

Regards,
MSRIT
"""
        )

        count += 1

    return {
        "message": "Notifications sent to all low-attendance students",
        "count": count
    }