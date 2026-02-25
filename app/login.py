"""
Handles portal login and logout for a teacher.
"""

import logging
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException

from app.config import PORTAL_URL, LOGIN_TIMEOUT
from app.models import PortalNotReachableError, LoginFailedException

logger = logging.getLogger(__name__)


def login(driver, username: str, password: str) -> None:
    """
    Open the portal, enter credentials, submit, and confirm login
    by waiting for the PROCTORSHIP navigation link.

    Raises:
        PortalNotReachableError: If the portal URL can't be loaded.
        LoginFailedException:    If PROCTORSHIP link is not found after submit.
    """
    logger.info("Navigating to portal: %s", PORTAL_URL)

    try:
        driver.get(PORTAL_URL)
    except WebDriverException as e:
        raise PortalNotReachableError(f"Cannot reach portal: {e}") from e

    wait = WebDriverWait(driver, LOGIN_TIMEOUT)

    try:
        # Enter username
        username_field = wait.until(EC.presence_of_element_located((By.ID, "myInput")))
        username_field.clear()
        username_field.send_keys(username)

        # Enter password
        password_field = driver.find_element(By.ID, "mypass")
        password_field.clear()
        password_field.send_keys(password)

        # Submit form
        submit_btn = driver.find_element(
            By.CSS_SELECTOR, "button[type='submit'], input[type='submit']"
        )
        submit_btn.click()

        logger.info("Login form submitted for user: %s", username)

        # Confirm login success
        wait.until(EC.presence_of_element_located((By.LINK_TEXT, "PROCTORSHIP")))
        logger.info("Login successful for user: %s", username)

    except TimeoutException as e:
        raise LoginFailedException(
            f"Login failed for '{username}': PROCTORSHIP link not found within {LOGIN_TIMEOUT}s."
        ) from e


def logout(driver) -> None:
    """Attempt a graceful logout. Failures are logged but not raised."""
    try:
        logout_link = driver.find_element(By.LINK_TEXT, "Logout")
        logout_link.click()
        logger.info("Logout successful.")
    except Exception as e:
        logger.warning("Logout step failed (non-fatal): %s", e)
