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
import shutil
import subprocess

import pytest
import selenium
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
from utilities import presentation
from utilities.helpers import take_screenshot

from _pytest.terminal import TerminalReporter

_original_write_ensure_prefix = TerminalReporter.write_ensure_prefix
_original_progress_fill = TerminalReporter._write_progress_information_filling_space


def _colored_write_ensure_prefix(self, prefix, extra="", **kwargs):
    """Print a whole verbose test line in one outcome color (green/red)."""
    if not extra:
        self.currentfspath = prefix
        self._line_markup = {}
        return
    self._line_markup = dict(kwargs)
    self._tw.line()
    self._tw.write(prefix.rstrip(" ") + " " + extra, **kwargs)
    self.currentfspath = -2


def _colored_progress_fill(self):
    """Color the percentage with the same markup as the test result word."""
    markup = getattr(self, "_line_markup", None)
    if not markup:
        return _original_progress_fill(self)
    msg = self._get_progress_information_message()
    fill = self._tw.fullwidth - self._tw.width_of_current_line - 1
    self.write(msg.rjust(fill), flush=True, **markup)


TerminalReporter.write_ensure_prefix = _colored_write_ensure_prefix
TerminalReporter._write_progress_information_filling_space = _colored_progress_fill

_SHOW_WALKTHROUGH = False
_WEBDRIVER_REPORTED = False


def pytest_sessionstart(session):
    """Show the Selenium version at the top of every test run."""
    config = session.config
    if hasattr(config, "workerinput"):
        return
    reporter = config.pluginmanager.getplugin("terminalreporter")
    if reporter is not None:
        browser = "Firefox" if BROWSER == "firefox" else "Chrome"
        mode = "headless" if HEADLESS else "visible"
        reporter.write_line(
            f"Selenium {selenium.__version__} | WebDriver: {browser} ({mode})"
        )


def _report_webdriver(browser, config):
    """Print the connected Chrome/Firefox version once per test run."""
    global _WEBDRIVER_REPORTED
    if _WEBDRIVER_REPORTED:
        return
    _WEBDRIVER_REPORTED = True
    reporter = config.pluginmanager.getplugin("terminalreporter")
    if reporter is None:
        return
    caps = browser.capabilities
    reporter.write_line(
        "Selenium session: "
        f"{caps.get('browserName', 'browser')} {caps.get('browserVersion', '')} | "
        f"session {browser.session_id}"
    )


ACCOUNT_ORDER = (
    "locked_out_user",
    "problem_user",
    "performance_glitch_user",
    "error_user",
    "visual_user",
)


def _is_full_run(config):
    """Return True when every test file is selected (no -k, no -m, no nodeid)."""
    args = [str(arg).replace("\\", "/").rstrip("/") for arg in config.args]
    return (
        not config.option.keyword
        and not config.option.markexpr
        and not getattr(config.option, "collectonly", False)
        and args in ([], ["tests"])
    )


def pytest_configure(config):
    """Write the HTML and JUnit reports into reports/ on every terminal run."""
    if getattr(config.option, "collectonly", False) or os.getenv(
        "SAUCEDEMO_NO_AUTO_REPORT"
    ) == "1":
        return
    reports_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "reports")
    if config.pluginmanager.hasplugin("html") and not getattr(
        config.option, "htmlpath", None
    ):
        os.makedirs(reports_dir, exist_ok=True)
        config.option.htmlpath = os.path.join(reports_dir, "test_report.html")
        config.option.self_contained_html = True
        config._auto_report_path = config.option.htmlpath
    if not getattr(config.option, "xmlpath", None):
        os.makedirs(reports_dir, exist_ok=True)
        config.option.xmlpath = os.path.join(reports_dir, "test_results.xml")


def _chrome_path():
    """Return the Chrome executable path when Chrome is installed."""
    local_chrome = os.path.join(
        os.getenv("LOCALAPPDATA", ""), "Google", "Chrome", "Application", "chrome.exe"
    )
    for candidate in (
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        local_chrome,
        shutil.which("chrome"),
        shutil.which("chrome.exe"),
    ):
        if candidate and os.path.exists(candidate):
            return candidate
    return None


def pytest_unconfigure(config):
    """Open the auto-generated HTML report in Chrome."""
    path = getattr(config, "_auto_report_path", None)
    if not path or hasattr(config, "workerinput") or not os.path.exists(path):
        return
    chrome = _chrome_path()
    if chrome:
        try:
            subprocess.Popen([chrome, path])
            return
        except OSError:
            pass
    if os.name == "nt":
        try:
            os.startfile(path)
        except OSError:
            pass
    else:
        import webbrowser
        from pathlib import Path

        webbrowser.open(Path(path).as_uri())


def pytest_collection_modifyitems(session, config, items):
    """Run the account-specific tests first, in the demo's account order."""
    global _SHOW_WALKTHROUGH

    def rank(item):
        for index, account in enumerate(ACCOUNT_ORDER):
            if account in item.name:
                return index
        return len(ACCOUNT_ORDER)

    items.sort(key=rank)
    _SHOW_WALKTHROUGH = not HEADLESS and _is_full_run(config)


@pytest.fixture(scope="session", autouse=True)
def walkthrough_show():
    """Play the six-account walkthrough before a visible full-suite run."""
    if not _SHOW_WALKTHROUGH:
        return
    from utilities import walkthrough

    try:
        walkthrough.main()
    except Exception as error:
        print(f"\nWalkthrough stopped: {type(error).__name__}: {error}")
    finally:
        walkthrough.restore()


def pytest_html_report_title(report):
    """Set the title shown on the pytest-html report."""
    report.title = "SauceDemo Automation Test Report"


def _build_chrome():
    """Create a Chrome WebDriver with the options the tests need."""
    options = webdriver.ChromeOptions()
    if HEADLESS or _SHOW_WALKTHROUGH:
        # "new" is the current headless mode in Chrome.
        options.add_argument("--headless=new")
    options.add_argument(f"--window-size={WINDOW_WIDTH},{WINDOW_HEIGHT}")
    # Flags that keep the browser stable on servers and CI machines.
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-notifications")
    options.add_argument("--log-level=3")
    # Stop Chrome's password manager from showing the save-password and
    # leaked-password bubbles, which would cover the page in visible runs.
    options.add_argument(
        "--disable-features=PasswordLeakDetection,AutofillServerCommunication"
    )
    options.add_experimental_option(
        "prefs",
        {
            "credentials_enable_service": False,
            "profile.password_manager_enabled": False,
            "profile.password_manager_leak_detection": False,
            "autofill.profile_enabled": False,
            "autofill.credit_card_enabled": False,
        },
    )
    # Hide the "Chrome is being controlled by automated software" bubble.
    options.add_experimental_option(
        "excludeSwitches", ["enable-automation", "enable-logging"]
    )
    options.add_experimental_option("useAutomationExtension", False)
    # Use the driver named in the CHROMEDRIVER environment variable when it
    # is set; otherwise let Selenium find a matching driver automatically.
    driver_path = os.getenv("CHROMEDRIVER", "").strip()
    service = ChromeService(driver_path) if driver_path else ChromeService()
    browser = webdriver.Chrome(service=service, options=options)
    if not HEADLESS and not _SHOW_WALKTHROUGH:
        # Install the cursor, highlight ring and banner script on every page.
        browser.execute_cdp_cmd(
            "Page.addScriptToEvaluateOnNewDocument",
            {"source": presentation.INIT_JS},
        )
    return browser


def _build_firefox():
    """Create a Firefox WebDriver (selected with BROWSER=firefox)."""
    options = webdriver.FirefoxOptions()
    if HEADLESS or _SHOW_WALKTHROUGH:
        options.add_argument("-headless")
    return webdriver.Firefox(options=options)


@pytest.fixture()
def driver(request):
    """Give each test a fresh browser and close it when the test ends."""
    visible_test = not HEADLESS and not _SHOW_WALKTHROUGH
    if visible_test:
        presentation.install()
        presentation.begin_test(request.node)
    try:
        browser = _build_firefox() if BROWSER == "firefox" else _build_chrome()
    except WebDriverException as error:
        # Turn the raw Selenium error into a hint that points to the fix.
        raise RuntimeError(
            "The browser could not be started. Check that Google Chrome is installed "
            "and that ChromeDriver matches its version. To use a specific driver, run "
            "set CHROMEDRIVER=C:\\path\\to\\chromedriver.exe before pytest."
        ) from error
    _report_webdriver(browser, request.config)
    browser.set_page_load_timeout(30)
    if visible_test:
        browser.maximize_window()
    yield browser
    if visible_test:
        presentation.hold()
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
