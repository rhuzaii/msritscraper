"""
Attendance modal extractor — selectors 100% verified from DevTools (Images 6 & 7).

Confirmed modal DOM structure (Image 7):
─────────────────────────────────────────────────────────────────────────────
div#TB_overlay.TB_overlayBG                  ← thickbox backdrop
  div#TB_window
    div#TB_ajaxContent                       ← modal body
      div.uk-padding-small                   ← inner wrapper (Image 6 tooltip)
        div.uk-clearfix
        div.uk-grid-collapse.uk-grid         ← chart area (CIE bar chart)
        div.uk-overflow-auto.uk-margin-small-top
          table.uk-table.uk-table-middle.cn-table   ← THE TABLE (Image 7)
            thead
              tr
                th rowspan=2  "Course Code/Name"   (width:15%)
                th rowspan=2  "Faculty"             (width:100%)
                th rowspan=2  "Course Type"
                th colspan=2 .uk-text-center  "Attendance"
                th colspan=4 .uk-text-center  "CIE"
              tr                                    ← sub-header row
                th "TOTAL %"
                th "PRESENT / TOTAL"
                th "NAME"
                th "MAX MARKS"
                th "OBTAINED MARKS"
                th "TOTAL"
            tbody
              tr
                td  Course Code/Name   e.g. "23CS62 - Cloud Computing..."
                td  Faculty            (may contain multiple faculty names)
                td  Course Type        e.g. "Theory", "Lab/Practical/Dra.."
                td  Total %            e.g. "0%"
                td  Present/Total      e.g. "/0"  or "10/13"
                td  CIE Name
                td  Max Marks
                td  Obtained Marks     or "Marks Not Entered"
                td  Total
─────────────────────────────────────────────────────────────────────────────

Close button (Image 6):  "Close or Esc Key" — thickbox standard = <div id="TB_closeAjaxWindow">
                          or anchor with id TB_closeWindowButton
"""

import logging
import time
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import (
    TimeoutException, NoSuchElementException, StaleElementReferenceException
)
from selenium.webdriver.common.keys import Keys

from app.config import SCRAPE_TIMEOUT
from app.models import AttendanceParseError

logger = logging.getLogger(__name__)


# ─── Confirmed selectors ──────────────────────────────────────────────────────
TB_CONTENT_ID = "TB_ajaxContent"          # thickbox modal body
TB_WINDOW_ID = "TB_window"               # outer thickbox window
TABLE_SELECTOR = "table.cn-table"        # confirmed: uk-table uk-table-middle cn-table


def _parse_percentage(text: str) -> float | None:
    """'78%' or '78.5' → 78.5. None if blank or unparseable."""
    try:
        cleaned = text.strip().replace("%", "").strip()
        if not cleaned:
            return None
        return float(cleaned)
    except (ValueError, AttributeError):
        return None


def _parse_fraction(text: str) -> tuple[int | None, int | None]:
    """
    Parse 'Present/Total' cell.
    Examples from Image 6:  "/0"  →  (None, 0)
                            "10/13" → (10, 13)
    Returns (attended, total).
    """
    try:
        text = text.strip()
        if "/" in text:
            left, right = text.split("/", 1)
            attended = int(left.strip()) if left.strip().isdigit() else None
            total = int(right.strip()) if right.strip().isdigit() else None
            return attended, total
    except (ValueError, AttributeError):
        pass
    return None, None


def _safe_cell_text(cells: list, index: int) -> str:
    """Return stripped text of cells[index], or '' if index out of range."""
    try:
        return cells[index].text.strip()
    except IndexError:
        return ""


def extract_attendance_from_modal(driver, dot_anchor) -> list[dict]:
    """
    Click the pink Performance dot (thickbox link), wait for the
    "Course wise - Status" modal, parse the cn-table, close modal.

    tbody row column mapping (confirmed Image 7):
      [0] Course Code/Name
      [1] Faculty
      [2] Course Type
      [3] Attendance Total %
      [4] Attendance Present/Total
      [5] CIE Name
      [6] CIE Max Marks
      [7] CIE Obtained Marks   (or "Marks Not Entered")
      [8] CIE Total

    Returns list of dicts with keys:
      subject_name, course_type, attendance_percentage,
      total_classes, attended_classes, cie_max_marks, cie_obtained_marks
    """
    wait = WebDriverWait(driver, SCRAPE_TIMEOUT)
    records = []

    try:
        # ── Click dot via JS (avoids element-not-interactable on thickbox) ───
        driver.execute_script("arguments[0].scrollIntoView({block:'center'});", dot_anchor)
        time.sleep(0.2)
        driver.execute_script("arguments[0].click();", dot_anchor)
        logger.debug("Pink dot clicked.")

        # ── Wait for thickbox overlay + content ──────────────────────────────
        try:
            wait.until(EC.visibility_of_element_located((By.ID, TB_CONTENT_ID)))
            logger.debug("TB_ajaxContent visible.")
        except TimeoutException:
            raise AttendanceParseError(
                f"Modal ({TB_CONTENT_ID}) did not appear within {SCRAPE_TIMEOUT}s."
            )

        # ── Wait for the cn-table to appear inside modal ──────────────────────
        try:
            wait.until(
                EC.presence_of_element_located(
                    (By.CSS_SELECTOR, f"#{TB_CONTENT_ID} {TABLE_SELECTOR} tbody tr")
                )
            )
        except TimeoutException:
            logger.warning("cn-table tbody rows not found — modal may be empty.")
            _close_modal(driver, wait)
            return records

        # ── Parse tbody rows ──────────────────────────────────────────────────
        tb_content = driver.find_element(By.ID, TB_CONTENT_ID)
        table = tb_content.find_element(By.CSS_SELECTOR, TABLE_SELECTOR)
        tbody_rows = table.find_elements(By.CSS_SELECTOR, "tbody tr")
        logger.debug("Found %d tbody rows in modal.", len(tbody_rows))

        for row in tbody_rows:
            cells = row.find_elements(By.TAG_NAME, "td")

            # Must have at least 5 cols (Course, Faculty, Type, Att%, Present/Total)
            if len(cells) < 5:
                continue

            subject_name = _safe_cell_text(cells, 0)
            if not subject_name:
                continue  # skip header-like empty rows

            course_type = _safe_cell_text(cells, 2)

            # Attendance columns (index 3 = Total%, index 4 = Present/Total)
            att_pct_text = _safe_cell_text(cells, 3)
            attendance_percentage = _parse_percentage(att_pct_text)

            fraction_text = _safe_cell_text(cells, 4)
            attended_classes, total_classes = _parse_fraction(fraction_text)

            # CIE columns (index 5=Name, 6=Max, 7=Obtained, 8=Total)
            cie_max = _safe_cell_text(cells, 6)
            cie_obtained = _safe_cell_text(cells, 7)  # May be "Marks Not Entered"

            records.append({
                "subject_name": subject_name,
                "course_type": course_type,
                "attendance_percentage": attendance_percentage,
                "total_classes": total_classes,
                "attended_classes": attended_classes,
                "cie_max_marks": cie_max if cie_max.isdigit() else None,
                "cie_obtained_marks": cie_obtained if cie_obtained.isdigit() else None,
            })

        logger.debug("Extracted %d subject records.", len(records))

    except AttendanceParseError:
        raise
    except StaleElementReferenceException as e:
        raise AttendanceParseError(f"Stale element in modal: {e}") from e
    except Exception as e:
        raise AttendanceParseError(f"Unexpected error: {e}") from e
    finally:
        _close_modal(driver, wait)

    return records


def _close_modal(driver, wait: WebDriverWait = None) -> None:
    """
    Close the thickbox modal.

    Thickbox close mechanisms (in priority order):
      1. div#TB_closeAjaxWindow  — thickbox standard close div
      2. a#TB_closeWindowButton  — thickbox close anchor
      3. Any element with 'Close' text inside #TB_window
      4. Escape key
    """
    if wait is None:
        wait = WebDriverWait(driver, 3)

    try:
        close_el = driver.find_element(By.ID, "TB_closeAjaxWindow")
        driver.execute_script("arguments[0].click();", close_el)
        logger.debug("Modal closed via #TB_closeAjaxWindow.")
    except NoSuchElementException:
        try:
            close_el = driver.find_element(By.ID, "TB_closeWindowButton")
            driver.execute_script("arguments[0].click();", close_el)
            logger.debug("Modal closed via #TB_closeWindowButton.")
        except NoSuchElementException:
            try:
                # "Close or Esc Key" text visible in Image 6
                close_el = driver.find_element(
                    By.XPATH,
                    f"//*[@id='{TB_WINDOW_ID}']//*[contains(text(),'Close')]"
                )
                driver.execute_script("arguments[0].click();", close_el)
                logger.debug("Modal closed via 'Close' text link.")
            except NoSuchElementException:
                driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
                logger.debug("Modal closed via Escape key.")

    # Wait for overlay to disappear
    time.sleep(0.4)
    try:
        wait.until(EC.invisibility_of_element_located((By.ID, TB_WINDOW_ID)))
        logger.debug("Thickbox overlay gone.")
    except TimeoutException:
        logger.warning("TB_window may not have fully closed — continuing anyway.")