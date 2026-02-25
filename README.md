# MSRIT Staff Attendance Scraper

A Selenium + PostgreSQL backend scraper for extracting proctee student attendance data from the MSRIT staff portal.

---

## Prerequisites

- Python 3.10+
- Google Chrome installed
- PostgreSQL running
- Machine on **college LAN or VPN** (portal is campus-restricted)

---

## Setup

### 1. Clone & install

```bash
git clone <repo>
cd scraper-service
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
# Edit .env with your DB credentials
```

### 3. Generate Fernet key (one-time)

```bash
python -c "from app.encryption import generate_key; print(generate_key())"
# Paste output into .env as FERNET_KEY
```

### 4. Initialize DB & add a teacher

```python
# Run interactively or create a seed script
from app.db import init_db, upsert_teacher
from app.encryption import encrypt_password

init_db()

upsert_teacher(
    name="Dr. Example",
    email="example@msrit.edu",
    portal_username="staff_username",
    portal_password_encrypted=encrypt_password("staff_password"),
)
```

### 5. Run the scraper

```bash
python -m app.main
```

---

## Docker

```bash
docker build -t msrit-scraper .
docker run --env-file .env msrit-scraper
```

---

## Project Structure

```
scraper-service/
├── app/
│   ├── __init__.py
│   ├── main.py          # Entry point — sequential teacher loop
│   ├── config.py        # Env-based configuration
│   ├── db.py            # PostgreSQL helpers + DDL
│   ├── encryption.py    # Fernet encrypt/decrypt
│   ├── scraper.py       # Driver setup + per-teacher orchestration
│   ├── login.py         # Portal login/logout
│   ├── proctorship.py   # Student card scraping
│   ├── attendance.py    # Dot-click + attendance extraction
│   └── models.py        # Custom exceptions
├── requirements.txt
├── .env.example
├── .gitignore
├── Dockerfile
└── README.md
```

---

## Selector Verification

Several selectors in `proctorship.py` and `attendance.py` are marked `# ← VERIFY`.
Use Chrome DevTools to inspect the live portal and update these before running.

Key selectors to confirm:
| File | What to verify |
|---|---|
| `proctorship.py` | Student card CSS class, name/USN/semester element selectors |
| `proctorship.py` | Attendance dot CSS class |
| `attendance.py` | Modal container selector, table row structure, close button |

---

## Scheduling (cron)

```cron
0 20 * * * cd /path/to/scraper-service && python -m app.main >> /var/log/msrit_scraper.log 2>&1
```

---

## Security Notes

- Passwords are AES-encrypted (Fernet) in the DB
- `.env` is git-ignored — never commit it
- Logs never contain plaintext passwords
- Use HTTPS only (portal enforces this)
