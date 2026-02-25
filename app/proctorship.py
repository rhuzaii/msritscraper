"""
Proctorship page scraper — selectors 100% verified from DevTools (Images 1–5).

Confirmed DOM structure:
─────────────────────────────────────────────────────────────────────────────
div.uk-width-expand.uk-margin-medium-bottom.cn-padleft-zero   ← each student block
  div.uk-grid.uk-grid-stack
    div.uk-width-1-1.uk-first-column
      div.uk-card.cn-classcard
        div.cn-bg-clearfix
          div.uk-grid.uk-flex-middle
            div.uk-width-2-5.uk-flex          ← [name + USN]
            div.uk-width-1-5.uk-text-center   ← [photo]
            div.uk-width-2-5                  ← [dots / actions]
─────────────────────────────────────────────────────────────────────────────

Pink dot (Performance) — confirmed from Image 5:
  <a href="...&task=performance&..." class="thickbox actual-popup"
     title is set on the img: <img title="Performance" class="cn-option-img"
     src=".../pink-fill.png">
  → Most reliable selector: a.thickbox[href*='task=performance']

Backlogs / Counselling — appear BELOW the card in sibling divs:
  div.uk-width-expand > ... > "Counselling Details : Last Counselled : none"
  div.uk-width-expand > ... > "No Backlogs"
"""

import logging
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException, NoSuchElementException, StaleElementReferenceException
)

from app.config import SCRAPE_TIMEOUT
from app.models import StudentParseError
from app.attendance import extract_attendance_from_modal

logger = logging.getLogger(__name__)


# ─── Top-level student block selector ────────────────────────────────────────
# Each student is wrapped in a div.uk-width-expand.cn-padleft-zero (Image 2/4)
STUDENT_BLOCK_SELECTOR = "div.cn-padleft-zero"

# Inner card confirmed: div.uk-card.cn-classcard (Image 4)
CARD_SELECTOR = "div.uk-card.cn-classcard"


def navigate_to_proctorship(driver) -> None:
    """Click PROCTORSHIP nav link and wait for student cards to render."""
    wait = WebDriverWait(driver, SCRAPE_TIMEOUT)
    link = wait.until(EC.element_to_be_clickable((By.LINK_TEXT, "PROCTORSHIP")))
    link.click()
    logger.info("Clicked PROCTORSHIP nav link.")

    try:
        # Wait for at least one student card to be present
        wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, CARD_SELECTOR)))
        logger.info("Proctorship page loaded — student cards present.")
    except TimeoutException:
        logger.warning("Timed out waiting for div.cn-classcard — page structure may differ.")


def _extract_name_and_usn(card) -> tuple[str, str, str]:
    """
    Extract student name, USN, semester from the card header section.

    Confirmed structure (Image 3 & 4):
      div.uk-width-2-5.uk-flex  (486×52px highlighted in Image 3)
        → contains name as a link and USN as sub-text

    Name example:  "VENKATACHALA V"
    USN line:      "1MS23CS211 | SEM06"
    """
    name = ""
    usn = ""
    semester = ""

    try:
        # The name+USN container — confirmed class from Image 3 tooltip
        info_div = card.find_element(By.CSS_SELECTOR, "div.uk-width-2-5.uk-flex")

        # Name: typically a link (blue text in Image 3)
        try:
            name = info_div.find_element(By.TAG_NAME, "a").text.strip()
        except NoSuchElementException:
            # Fallback: first non-empty text node
            name = info_div.text.split("\n")[0].strip()

        # USN line: "1MS23CS211 | SEM06"
        full_text = info_div.text.strip()
        lines = [l.strip() for l in full_text.split("\n") if l.strip()]
        if len(lines) > 1:
            usn_line = lines[1]
        else:
            # Try splitting by the pipe after name
            usn_line = full_text.replace(name, "").strip()

        if "|" in usn_line:
            parts = usn_line.split("|")
            usn = parts[0].strip()
            semester = parts[1].strip()
        else:
            usn = usn_line.strip()

    except NoSuchElementException:
        pass

    return name, usn, semester


def _extract_registration_status(card) -> str:
    """
    Registration/fees status — shown as colored text in card header (Image 1 & 3).

    Examples:
      "Fees Status for this Year: PAID"
      "Registration is verified on 30-11-0001 Fees Status for this Year: PAID"
    """
    try:
        # Text containing "Registration" or "Fees Status" inside the card
        el = card.find_element(
            By.XPATH,
            ".//*[contains(text(),'Fees Status') or contains(text(),'Registration')]"
        )
        return el.text.strip()
    except NoSuchElementException:
        return "Unknown"


def _extract_backlogs(student_block) -> str:
    """
    Backlogs shown BELOW the card in the same student block (Image 1 & 3).

    Example:  "No Backlogs"
    The label "Backlogs Attempts" is a th/td, and the value is adjacent.
    """
    try:
        el = student_block.find_element(
            By.XPATH,
            ".//*[contains(text(),'No Backlogs') or "
            "(contains(text(),'Backlogs') and not(contains(text(),'Attempts')))]"
        )
        return el.text.strip()
    except NoSuchElementException:
        return "Unknown"


def _find_pink_dot(card):
    """
    Locate the Performance (pink) dot anchor inside a student card.

    Confirmed from Image 5 DevTools:
      <a href="...&task=performance&...&tmpl=noticeboard"
         class="thickbox actual-popup">
        <img src=".../pink-fill.png"
             class="cn-option-img"
             title="Performance">   ← title attribute confirmed
      </a>

    Selector priority:
      1. a.thickbox[href*='task=performance']   ← most specific, URL-based
      2. a.thickbox img[title='Performance']    ← title attribute on img
      3. a.thickbox img[src*='pink']            ← src fallback
      4. a.thickbox (index 1)                   ← position fallback (2nd dot)
    """
    # 1. URL contains task=performance
    try:
        return card.find_element(
            By.CSS_SELECTOR, "a.thickbox[href*='task=performance']"
        )
    except NoSuchElementException:
        pass

    # 2. img title="Performance"
    try:
        img = card.find_element(
            By.CSS_SELECTOR, "img.cn-option-img[title='Performance']"
        )
        return img.find_element(By.XPATH, "./..")  # parent <a>
    except NoSuchElementException:
        pass

    # 3. src contains 'pink'
    try:
        img = card.find_element(
            By.CSS_SELECTOR, "img.cn-option-img[src*='pink']"
        )
        return img.find_element(By.XPATH, "./..")
    except NoSuchElementException:
        pass

    # 4. Position fallback — Performance is 2nd dot per legend (Image 3)
    dots = card.find_elements(By.CSS_SELECTOR, "a.thickbox.actual-popup")
    if len(dots) > 1:
        return dots[1]
    elif dots:
        return dots[0]

    return None


def scrape_all_students(driver) -> list[dict]:
    """
    Scrape all student blocks on the Proctorship page.

    Each student block (div.cn-padleft-zero) contains:
      - div.cn-classcard  → name, USN, semester, reg status, dots
      - sibling divs      → counselling details, backlogs
    """
    wait = WebDriverWait(driver, SCRAPE_TIMEOUT)

    # Get all student wrapper blocks
    student_blocks = driver.find_elements(By.CSS_SELECTOR, STUDENT_BLOCK_SELECTOR)
    total = len(student_blocks)
    logger.info("%d student blocks found on page.", total)

    if total == 0:
        logger.warning(
            "No student blocks found with selector '%s'. "
            "Try inspecting the page and updating STUDENT_BLOCK_SELECTOR.",
            STUDENT_BLOCK_SELECTOR
        )

    students_data = []

    for idx in range(total):
        try:
            # Re-fetch each iteration to prevent stale references
            student_blocks = driver.find_elements(By.CSS_SELECTOR, STUDENT_BLOCK_SELECTOR)
            if idx >= len(student_blocks):
                logger.warning("Block index %d out of range after re-fetch.", idx)
                break

            block = student_blocks[idx]

            # Find the inner card
            try:
                card = block.find_element(By.CSS_SELECTOR, CARD_SELECTOR)
            except NoSuchElementException:
                logger.warning("No cn-classcard found in block #%d — skipping.", idx + 1)
                continue

            # ── Extract metadata ──────────────────────────────────────────────
            name, usn, semester = _extract_name_and_usn(card)

            if not usn:
                logger.warning("USN not found in block #%d — skipping.", idx + 1)
                continue

            reg_status = _extract_registration_status(card)
            backlogs_status = _extract_backlogs(block)  # block, not just card

            logger.info(
                "Student %d/%d — USN: %s | Name: %s | Sem: %s",
                idx + 1, total, usn, name, semester
            )

            # ── Find and click pink dot ───────────────────────────────────────
            pink_dot = _find_pink_dot(card)
            attendance_records = []

            if pink_dot:
                try:
                    attendance_records = extract_attendance_from_modal(driver, pink_dot)
                    logger.info(
                        "Student %d/%d — %d subject records extracted.",
                        idx + 1, total, len(attendance_records)
                    )
                except Exception as e:
                    logger.error("Attendance failed for %s: %s", usn, e)
            else:
                logger.warning("Pink (Performance) dot not found for %s.", usn)

            students_data.append({
                "name": name,
                "usn": usn,
                "semester": semester,
                "registration_status": reg_status,
                "backlogs_status": backlogs_status,
                "attendance": attendance_records,
            })

        except StaleElementReferenceException as e:
            logger.error("Stale element on block #%d: %s", idx + 1, e)
            continue
        except StudentParseError as e:
            logger.error("Parse error on block #%d: %s", idx + 1, e)
            continue
        except Exception as e:
            logger.error("Unexpected error on block #%d: %s", idx + 1, e)
            continue

    logger.info("Done. %d/%d students successfully processed.", len(students_data), total)
    return students_data