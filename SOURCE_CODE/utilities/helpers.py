"""Small helper functions used across the test project.

- parse_price: turns "$29.99" into the number 29.99.
- take_screenshot: saves a PNG into the screenshots folder with a
  timestamped, unique file name.
- is_element_present: checks whether an element exists (handy for quick
  scripts; page objects use BasePage.is_present instead).
"""

import os
import re
import uuid
from datetime import datetime

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

# The screenshots folder sits next to the project folders (not inside
# utilities), so go up one level from this file.
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCREENSHOT_DIR = os.path.join(PROJECT_ROOT, "screenshots")


def parse_price(text):
    """Extract the first number from a price label, e.g. "$29.99" -> 29.99."""
    match = re.search(r"[\d.]+", text)
    return float(match.group()) if match else 0.0


def take_screenshot(driver, name):
    """Save a screenshot for a test and return the file path.

    The file name is the test name plus a timestamp and a short random
    suffix, so every failure gets its own PNG and nothing is overwritten.
    """
    os.makedirs(SCREENSHOT_DIR, exist_ok=True)
    # Replace characters that are not allowed in Windows file names.
    safe_name = re.sub(r"[^\w\-]+", "_", name)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{safe_name}_{timestamp}_{uuid.uuid4().hex[:6]}.png"
    path = os.path.join(SCREENSHOT_DIR, filename)
    driver.save_screenshot(path)
    return path


def is_element_present(driver, locator, timeout=3):
    """Return True if the element exists on the page within the timeout."""
    try:
        WebDriverWait(driver, timeout).until(EC.presence_of_element_located(locator))
        return True
    except TimeoutException:
        return False
