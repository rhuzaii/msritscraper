# MSRIT Notification Service

A FastAPI-based microservice for sending email alerts to students with low attendance.

---

## 📌 Overview

This service fetches students with attendance below threshold from the backend and sends email notifications.

Supports:
- Manual notification (single student)
- Bulk notification (all low-attendance students)

---

## Prerequisites

- Python 3.10+
- Backend service running (attendance-threshold-backend)
- Gmail account with App Password enabled

---

## Setup

### 1. Clone & install

```bash
cd notification
pip install -r requirements.txt
```
### 2. Configure environment

```bash
cp .env.example .env
# Edit .env with your DB credentials
EMAIL_USER=your_email@gmail.com
EMAIL_PASS=your_app_password
```

### 3. Run the service

```bash
uvicorn main:app --reload --port 8001
```

### API Endpoints

```bash
🔹 Manual Notification
POST /notify/manual/{usn}

#Sends notification to a specific student.
```

```bash
🔹 Bulk Notification
POST /notify/all

#Sends notifications to all students below attendance threshold.
```

```bash
🔹 Project Structure
notification/
├── main.py              # FastAPI app + endpoints
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
```


## Docker

```bash
docker build -t msrit-notification .
docker run --env-file .env -p 8001:8001 msrit-notification
```

---

## Project Structure

```
scraper-service/
│
├── app/
│   ├── __init__.py
│   └── main.py              # Entry point — sequential teacher loop
│
├── notification/
│   │
│   ├── __pycache__/         
│   │
│   ├── venv/                
│   │
│   ├── .env                 # Environment variables
│   ├── .env.example         # Sample environment config
│   │
│   ├── main.py              # FastAPI app + notification endpoints
│   │
│   ├── requirements.txt     # Python dependencies
│   │
│   ├── .gitignore           # Git ignore rules
│   ├── Dockerfile           # Container setup
│   │
│   └── README.md            # Documentation
│
├── requirements.txt
├── .env.example
├── .gitignore
├── Dockerfile
└── README.md
```

---

## Future Enhancements
- Send emails to actual student email IDs (dynamic fetch)
- Add scheduling (cron jobs)
- Retry mechanism for failed emails
- Logging + monitoring

---

## Contribution

- Implemented notification service
- Integrated with backend via API
- Added manual and bulk notification features

---

## Push Changes

```bash
git add notification/README.md
git commit -m "Add notification service README"
git push origin <your-branch>
```

---

## Security Notes

- Passwords are AES-encrypted (Fernet) in the DB
- `.env` is git-ignored — never commit it
- Logs never contain plaintext passwords
- Use HTTPS only (portal enforces this)
