"""Pytest setup and shared fixtures.

Pytest loads this file automatically before running any test. It provides:
- the browser factory (Chrome by default, Firefox when BROWSER=firefox),
- the `driver`, `login_page` and `logged_in_driver` fixtures,
- the title shown on the pytest-html report,
- an automatic failure screenshot that is saved to the screenshots folder
  and embedded in the HTML report.
"""

import base64
import os

import pytest
from selenium import webdriver
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config.config import (
    BROWSER,
    DEFAULT_TIMEOUT,
    HEADLESS,
    PASSWORD,
    STANDARD_USER,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
)
from pages.login_page import LoginPage
from utilities.helpers import take_screenshot


def pytest_html_report_title(report):
    """Set the title shown on the pytest-html report."""
    report.title = "SauceDemo Automation Test Report"


def _build_chrome():
    """Create a Chrome WebDriver with the options the tests need."""
    options = webdriver.ChromeOptions()
    if HEADLESS:
        # "new" is the current headless mode in Chrome.
        options.add_argument("--headless=new")
    options.add_argument(f"--window-size={WINDOW_WIDTH},{WINDOW_HEIGHT}")
    # Flags that keep the browser stable on servers and CI machines.
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-notifications")
    options.add_argument("--log-level=3")
    # Hide the "Chrome is being controlled by automated software" bubble.
    options.add_experimental_option(
        "excludeSwitches", ["enable-automation", "enable-logging"]
    )
    options.add_experimental_option("useAutomationExtension", False)
    # Use the driver named in the CHROMEDRIVER environment variable when it
    # is set; otherwise let Selenium find a matching driver automatically.
    driver_path = os.getenv("CHROMEDRIVER", "").strip()
    service = ChromeService(driver_path) if driver_path else ChromeService()
    return webdriver.Chrome(service=service, options=options)


def _build_firefox():
    """Create a Firefox WebDriver (selected with BROWSER=firefox)."""
    options = webdriver.FirefoxOptions()
    if HEADLESS:
        options.add_argument("-headless")
    return webdriver.Firefox(options=options)


@pytest.fixture()
def driver():
    """Give each test a fresh browser and close it when the test ends."""
    try:
        browser = _build_firefox() if BROWSER == "firefox" else _build_chrome()
    except WebDriverException as error:
        # Turn the raw Selenium error into a hint that points to the fix.
        raise RuntimeError(
            "The browser could not be started. Check that Google Chrome is installed "
            "and that ChromeDriver matches its version. To use a specific driver, run "
            "set CHROMEDRIVER=C:\\path\\to\\chromedriver.exe before pytest."
        ) from error
    browser.set_page_load_timeout(30)
    if not HEADLESS:
        browser.maximize_window()
    yield browser
    browser.quit()


@pytest.fixture()
def login_page(driver):
    """Return a LoginPage object that uses the test's browser."""
    return LoginPage(driver)


@pytest.fixture()
def logged_in_driver(driver):
    """Return a browser that is already logged in as standard_user."""
    page = LoginPage(driver)
    page.open()
    page.login(STANDARD_USER, PASSWORD)
    WebDriverWait(driver, DEFAULT_TIMEOUT).until(EC.url_contains("inventory.html"))
    return driver


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item, call):
    """Save a screenshot and attach it to the report when a test fails.

    The screenshot is written to the screenshots folder (see
    utilities.helpers.take_screenshot) and is also embedded in the
    pytest-html report as a base64 image, so the failure evidence can be
    seen directly inside the report.
    """
    report = yield
    if report.when == "call" and report.failed:
        # Tests may ask for the "driver" or the "logged_in_driver" fixture.
        driver = item.funcargs.get("driver") or item.funcargs.get("logged_in_driver")
        if driver is not None:
            screenshot = None
            try:
                screenshot = take_screenshot(driver, item.name)
            except Exception:
                # A screenshot problem must never hide the real test failure.
                screenshot = None
            # pytest-html is optional, so its import stays inside this guard.
            if screenshot and item.config.pluginmanager.hasplugin("html"):
                from pytest_html import extras

                with open(screenshot, "rb") as image_file:
                    encoded = base64.b64encode(image_file.read()).decode("utf-8")
                report.extras = getattr(report, "extras", []) + [
                    extras.image(encoded, name=item.name)
                ]
    return report
