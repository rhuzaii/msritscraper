"""Custom exceptions for the scraper service."""


class PortalNotReachableError(Exception):
    """Raised when the MSRIT staff portal cannot be reached (network/VPN issue)."""


class LoginFailedException(Exception):
    """Raised when login credentials are invalid or PROCTORSHIP link not found after login."""


class StudentParseError(Exception):
    """Raised when a student card cannot be parsed. Non-fatal — scraper continues."""


class AttendanceParseError(Exception):
    """Raised when attendance modal/page cannot be parsed for a student."""
