"""
Selenium WebDriver setup and per-teacher scraping orchestration.
"""

import logging
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service

from app.config import HEADLESS, CHROME_DRIVER_PATH
from app.login import login, logout
from app.proctorship import navigate_to_proctorship, scrape_all_students
from app.models import PortalNotReachableError, LoginFailedException

logger = logging.getLogger(__name__)


def build_driver() -> webdriver.Chrome:
    """Return a configured Chrome WebDriver."""
    options = Options()
    if HEADLESS:
        options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--log-level=3")

    if CHROME_DRIVER_PATH:
        service = Service(executable_path=CHROME_DRIVER_PATH)
    else:
        # Requires webdriver-manager: pip install webdriver-manager
        from webdriver_manager.chrome import ChromeDriverManager
        service = Service(ChromeDriverManager().install())

    driver = webdriver.Chrome(service=service, options=options)
    driver.set_page_load_timeout(30)
    return driver


def scrape_teacher(teacher: dict) -> list[dict]:
    """
    Full scrape lifecycle for one teacher:
      1. Build driver
      2. Login
      3. Navigate to Proctorship
      4. Scrape all students + attendance
      5. Logout
      6. Quit driver

    Returns list of student dicts with attendance nested.
    Raises LoginFailedException / PortalNotReachableError on hard failures.
    """
    username = teacher["portal_username"]
    logger.info("=== Starting scrape for teacher: %s (%s) ===", teacher["name"], username)

    driver = build_driver()
    try:
        login(driver, username, teacher["_plain_password"])
        navigate_to_proctorship(driver)
        students = scrape_all_students(driver)
        logout(driver)
        logger.info("=== Completed scrape for teacher: %s — %d students ===", teacher["name"], len(students))
        return students

    except (PortalNotReachableError, LoginFailedException):
        raise  # Propagate to main for handling

    except Exception as e:
        logger.error("Unexpected error during scrape for %s: %s", username, e)
        raise

    finally:
        driver.quit()
        logger.debug("Browser closed for teacher: %s", username)
