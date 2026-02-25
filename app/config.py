import os
from dotenv import load_dotenv

load_dotenv()

# Portal
PORTAL_URL = os.getenv("PORTAL_URL", "https://staff.msrit.edu")
LOGIN_TIMEOUT = int(os.getenv("LOGIN_TIMEOUT", "15"))
SCRAPE_TIMEOUT = int(os.getenv("SCRAPE_TIMEOUT", "10"))

# PostgreSQL
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_NAME = os.getenv("DB_NAME", "msrit_attendance")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")

# Encryption
FERNET_KEY = os.getenv("FERNET_KEY", "")  # Generate once with encryption.generate_key()

# Chrome
HEADLESS = os.getenv("HEADLESS", "true").lower() == "true"
CHROME_DRIVER_PATH = os.getenv("CHROME_DRIVER_PATH", None)  # None = auto-detect via webdriver-manager
