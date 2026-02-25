"""
Handles Fernet (AES-128-CBC) symmetric encryption for storing portal passwords.

Usage:
    # One-time: generate and store key in .env
    key = generate_key()

    # Encrypt before storing in DB
    encrypted = encrypt_password("mypassword")

    # Decrypt before using in scraper
    plain = decrypt_password(encrypted)
"""

from cryptography.fernet import Fernet
from app.config import FERNET_KEY
import logging

logger = logging.getLogger(__name__)


def generate_key() -> str:
    """Generate a new Fernet key. Run once and store in .env as FERNET_KEY."""
    key = Fernet.generate_key()
    return key.decode()


def _get_fernet() -> Fernet:
    if not FERNET_KEY:
        raise ValueError("FERNET_KEY is not set in environment variables.")
    return Fernet(FERNET_KEY.encode())


def encrypt_password(plain_text: str) -> str:
    """Encrypt a plaintext password. Returns a base64 token string."""
    f = _get_fernet()
    token = f.encrypt(plain_text.encode())
    return token.decode()


def decrypt_password(encrypted: str) -> str:
    """Decrypt an encrypted password token. Returns plaintext."""
    f = _get_fernet()
    plain = f.decrypt(encrypted.encode())
    return plain.decode()
