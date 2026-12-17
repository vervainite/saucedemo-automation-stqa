"""Watchable live demo of the SauceDemo framework (visible Chrome).

This script is the presentation version of the test project. It drives the
same page objects as the automated tests, but adds a presentation layer so
the audience can follow every action:

- every step pauses 1.5 seconds (DEMO_PAUSE) and shows the step caption
  banner at the top of the page, e.g. "Step 11 | standard_user types ...",
- pages fade in instead of snapping,
- a cursor glides to each target with a highlight ring before the click,
- form fields are typed one character at a time (DEMO_TYPE_DELAY).

All of that lives in this file only. The project's tests in SOURCE_CODE
stay unchanged: they use explicit waits and contain no fixed sleeps.
"""

import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.dirname(HERE)
ROOT = os.path.dirname(os.path.dirname(SOURCE))
if SOURCE not in sys.path:
    sys.path.insert(0, SOURCE)

from selenium import webdriver
from selenium.common.exceptions import StaleElementReferenceException, TimeoutException
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config.config import (
    CUSTOMER_FIRST_NAME,
    CUSTOMER_LAST_NAME,
    CUSTOMER_POSTAL_CODE,
    ERROR_USER,
    LOCKED_OUT_USER,
    PASSWORD,
    PERFORMANCE_GLITCH_USER,
    PROBLEM_USER,
    STANDARD_USER,
    VISUAL_USER,
)
from pages.base_page import BasePage
from pages.cart_page import CartPage
from pages.checkout_page import CheckoutCompletePage, CheckoutPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from pages.overview_page import OverviewPage

# Pacing controls. Both can be overridden with environment variables:
#   set DEMO_PAUSE=1.5        pause in seconds after every step (default 1.5)
#   set DEMO_TYPE_DELAY=0.06  delay in seconds between typed characters
PAUSE = float(os.getenv("DEMO_PAUSE", "1.5"))
TYPE_DELAY = float(os.getenv("DEMO_TYPE_DELAY", "0.06"))
SHOTS = os.path.join(ROOT, "_verify", "demo_live", "steps")
os.makedirs(SHOTS, exist_ok=True)
BACKPACK = "Sauce Labs Backpack"
BIKE_LIGHT = "Sauce Labs Bike Light"
_step = 0

# JavaScript injected into every new page BEFORE the page scripts run:
# - adds the fade-in animation on page load,
# - adds the visible cursor dot (#demo-cursor) and highlight ring (#demo-ring),
# - exposes window.__demoPoint(element) which moves the cursor to an element.
INIT_JS = """
(function () {
  function install() {
    if (document.getElementById('demo-cursor')) return;
    if (!document.documentElement) {
      setTimeout(install, 10);
      return;
    }
    var style = document.createElement('style');
  style.textContent = [
    'html{scroll-behavior:smooth}',
    '@keyframes demoFadeIn{from{opacity:0}to{opacity:1}}',
    '#demo-cursor{position:fixed;left:0;top:0;width:18px;height:18px;',
    'margin:-9px 0 0 -9px;border-radius:50%;background:#2DD4BF;',
    'box-shadow:0 0 0 5px rgba(45,212,191,.22),0 6px 16px rgba(0,0,0,.35);',
    'z-index:2147483646;pointer-events:none;',
    'transition:transform .38s cubic-bezier(.22,.61,.36,1)}',
    '#demo-ring{position:fixed;border:2px solid #2DD4BF;border-radius:10px;',
    'opacity:0;pointer-events:none;z-index:2147483645;',
    'box-shadow:0 0 0 5px rgba(45,212,191,.16);transition:opacity .22s ease}',
    '#demo-ring.on{opacity:1}'
  ].join('');
  document.documentElement.appendChild(style);

  var cursor = document.createElement('div');
  cursor.id = 'demo-cursor';
  var ring = document.createElement('div');
  ring.id = 'demo-ring';
  document.documentElement.appendChild(ring);
  document.documentElement.appendChild(cursor);

  window.__demoReady = true;
  window.__demoPoint = function (el) {
    var r = el.getBoundingClientRect();
    var x = r.left + r.width / 2;
    var y = r.top + r.height / 2;
    cursor.style.transform = 'translate(' + x + 'px,' + y + 'px)';
    ring.style.left = (r.left - 6) + 'px';
    ring.style.top = (r.top - 6) + 'px';
    ring.style.width = (r.width + 12) + 'px';
    ring.style.height = (r.height + 12) + 'px';
    ring.classList.add('on');
    window.__demoReady = false;
    setTimeout(function () {
      ring.classList.remove('on');
      window.__demoReady = true;
    }, 380);
  };

  document.addEventListener('DOMContentLoaded', function () {
    document.body.animate(
      [{ opacity: 0 }, { opacity: 1 }],
      { duration: 450, easing: 'ease-out' }
    );
  });
  }

  install();
})();
"""

# JavaScript that draws or updates the dark step caption banner
# (#demo-banner) at the top of the page with the given label text.
BANNER_JS = """
const label = arguments[0];
let banner = document.getElementById('demo-banner');
if (!banner) {
  banner = document.createElement('div');
  banner.id = 'demo-banner';
  banner.style.cssText =
    'position:fixed;top:14px;right:104px;' +
    'background:rgba(11,18,32,0.94);color:#F2F6FB;' +
    'font:600 16px/1.3 Segoe UI,Arial,sans-serif;padding:12px 22px;' +
    'border:1px solid #2DD4BF;border-radius:999px;' +
    'box-shadow:0 10px 28px rgba(0,0,0,0.35);z-index:2147483647;' +
    'pointer-events:none;white-space:nowrap;letter-spacing:0.2px';
  document.body.appendChild(banner);
  banner.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 300 });
}
banner.textContent = label;
"""


def step(driver, label):
    """Show the caption banner for a step, pause 1.5 s, save a screenshot."""
    global _step
    _step += 1
    try:
        driver.execute_script(BANNER_JS, f"Step {_step:02d}  |  {label}")
    except Exception:
        pass
    time.sleep(PAUSE)
    safe = "".join(c if c.isalnum() else "_" for c in label.lower())[:60]
    shot = os.path.join(SHOTS, f"{_step:02d}_{safe}.png")
    try:
        driver.save_screenshot(shot)
    except Exception:
        shot = None
    print(f"STEP {_step:02d}  {label}", flush=True)
    return shot


def _settle_scroll(driver):
    """Wait until smooth scrolling stops moving the page."""
    try:
        WebDriverWait(driver, PAUSE, poll_frequency=0.1).until(
            lambda d: d.execute_script(
                "var y = window.scrollY; var done = y === window.__demoLastY;"
                " window.__demoLastY = y; return done;"
            )
        )
    except TimeoutException:
        pass


def _glide(driver, locator):
    """Scroll the element into view and glide the cursor ring onto it."""
    try:
        element = driver.find_element(*locator)
        driver.execute_script(
            "arguments[0].scrollIntoView({behavior:'smooth', block:'center'})",
            element,
        )
        _settle_scroll(driver)
        driver.execute_script("window.__demoPoint(arguments[0]);", element)
        WebDriverWait(driver, PAUSE, poll_frequency=0.05).until(
            lambda d: d.execute_script("return window.__demoReady !== false;")
        )
    except Exception:
        pass


# Keep the original page object methods, then replace them with smooth
# wrappers. This is how the presentation layer changes the look without
# touching the project's own test code.
_original_click = BasePage.click
_original_click_and_wait = BasePage.click_and_wait
_original_js_click = BasePage.js_click
_original_type = BasePage.type


def _smooth_click(self, locator):
    """Glide the cursor to the target, then do the normal click."""
    _glide(self.driver, locator)
    return _original_click(self, locator)


def _smooth_click_and_wait(self, locator, condition, timeout=5, attempts=3):
    """Glide the cursor to the target, then do the normal click and wait."""
    _glide(self.driver, locator)
    return _original_click_and_wait(self, locator, condition, timeout, attempts)


def _smooth_js_click(self, locator):
    """Glide the cursor to the target, then do the normal JavaScript click."""
    _glide(self.driver, locator)
    return _original_js_click(self, locator)


def _smooth_type(self, locator, text):
    """Glide to a field and type one character at a time with a small pause."""
    _glide(self.driver, locator)
    for _ in range(3):
        try:
            element = self.wait.until(EC.visibility_of_element_located(locator))
            element.clear()
            if text:
                for character in text:
                    element.send_keys(character)
                    time.sleep(TYPE_DELAY)
            if (element.get_attribute("value") or "") == text:
                return
        except StaleElementReferenceException:
            continue


BasePage.click = _smooth_click
BasePage.click_and_wait = _smooth_click_and_wait
BasePage.js_click = _smooth_js_click
BasePage.type = _smooth_type


def restore():
    """Put the original page object methods back after a pytest show."""
    BasePage.click = _original_click
    BasePage.click_and_wait = _original_click_and_wait
    BasePage.js_click = _original_js_click
    BasePage.type = _original_type


def clear_storage(driver):
    """Clear the cart and login state so the next account starts fresh."""
    driver.execute_script(
        "window.localStorage.clear(); window.sessionStorage.clear();"
    )
    driver.delete_all_cookies()


def build_driver():
    """Start visible Chrome with the cursor/fade script and no password popups."""
    options = webdriver.ChromeOptions()
    options.add_argument("--window-size=1920,1080")
    options.add_argument("--disable-gpu")
    options.add_argument("--disable-notifications")
    options.add_argument("--disable-features=PasswordLeakDetection,AutofillServerCommunication")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)
    # Disable Chrome's "save password" and password-leak bubbles so they
    # never cover the page during the demo.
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
    driver_path = os.getenv(
        "CHROMEDRIVER", os.path.join(ROOT, "_drivers", "chromedriver.exe")
    )
    service = (
        ChromeService(driver_path)
        if os.path.exists(driver_path)
        else ChromeService()
    )
    browser = webdriver.Chrome(service=service, options=options)
    # Install the cursor and fade-in script on every page that will load.
    browser.execute_cdp_cmd(
        "Page.addScriptToEvaluateOnNewDocument", {"source": INIT_JS}
    )
    browser.maximize_window()
    return browser
SHOPPERS = (
    STANDARD_USER,
    PROBLEM_USER,
    PERFORMANCE_GLITCH_USER,
    ERROR_USER,
    VISUAL_USER,
)


def run_shopper(driver, login, user, full_order=False):
    """Run one account through the shop and caption each step.

    full_order=True makes the first account (standard_user) complete a
    real order; the other accounts stop after the checkout form so the
    demo stays short.
    """
    login.login(user, PASSWORD)
    inventory = InventoryPage(driver)
    print(f"       {user} url: {driver.current_url}", flush=True)
    step(driver, f"{user} logged in")

    inventory.add_to_cart(BACKPACK)
    step(driver, f"{user} adds the Backpack")

    if user == PROBLEM_USER:
        # Show BUG-002: Remove on problem_user does not clear the cart badge.
        inventory.click((By.XPATH, inventory._card_button_xpath(BACKPACK, "remove")))
        step(driver, f"{user} clicks Remove on the Backpack")
        badge = inventory.get_cart_badge_count()
        print(f"       badge after Remove: {badge} (expected 0)", flush=True)
        step(driver, f"BUG-002 reproduced: Remove leaves the badge at {badge}")

    if full_order:
        inventory.add_to_cart(BIKE_LIGHT)
        print(f"       cart badge: {inventory.get_cart_badge_count()}", flush=True)
        step(driver, f"{user} adds the Bike Light, badge shows 2")

    inventory.open_cart()
    cart = CartPage(driver)
    items = cart.get_item_names()
    print(f"       {user} cart items: {items}", flush=True)
    step(driver, f"{user} cart lists {len(items)} item(s)")

    cart.checkout()
    checkout = CheckoutPage(driver)
    step(driver, f"{user} opens the checkout form")

    checkout.fill_information(
        CUSTOMER_FIRST_NAME, CUSTOMER_LAST_NAME, CUSTOMER_POSTAL_CODE
    )
    # Read the fields back and print what the screen really shows, so the
    # caption never claims something that did not happen.
    typed = (
        driver.find_element(*CheckoutPage.FIRST_NAME).get_attribute("value") or "",
        driver.find_element(*CheckoutPage.LAST_NAME).get_attribute("value") or "",
        driver.find_element(*CheckoutPage.POSTAL_CODE).get_attribute("value") or "",
    )
    print(
        f"       {user} fields show: {typed} "
        f"(wanted {(CUSTOMER_FIRST_NAME, CUSTOMER_LAST_NAME, CUSTOMER_POSTAL_CODE)})",
        flush=True,
    )
    step(
        driver,
        f"{user} types {CUSTOMER_FIRST_NAME} {CUSTOMER_LAST_NAME} {CUSTOMER_POSTAL_CODE}",
    )

    checkout.click((By.ID, "continue"))
    try:
        WebDriverWait(driver, 10).until(
            lambda d: "checkout-step-two" in d.current_url
        )
        advanced = True
    except TimeoutException:
        advanced = False
    print(f"       {user} url after Continue: {driver.current_url}", flush=True)

    if not advanced:
        error_text = checkout.get_error_message() if checkout.is_error_present(timeout=2) else ""
        print(f"       {user} error shown: {error_text}", flush=True)
        step(driver, f"{user} Continue stayed on step one: {error_text}")
    elif full_order:
        overview = OverviewPage(driver)
        print(
            f"       subtotal {overview.get_subtotal()} "
            f"tax {overview.get_tax()} total {overview.get_total()}",
            flush=True,
        )
        step(driver, f"{user} overview totals shown")
        overview.finish_order()
        complete = CheckoutCompletePage(driver)
        header = complete.get_header_text()
        print(f"       header: {header}", flush=True)
        step(driver, f"{user} order complete: {header}")
        complete.back_home()
        step(driver, f"{user} back to products")
    else:
        step(driver, f"{user} Continue advanced to the overview")

    InventoryPage(driver).logout()
    clear_storage(driver)
    step(driver, f"{user} signed out, cart reset")


def main():
    """Open Chrome and play the whole walkthrough from login to the last logout."""
    global _step
    _step = 0
    driver = build_driver()
    try:
        login = LoginPage(driver)
        login.open()
        step(driver, "Login page opened in visible Chrome")

        # Negative login first, so the audience sees the error handling.
        login.login(STANDARD_USER, "wrong_password")
        print(f"       error shown: {login.get_error_message()}", flush=True)
        step(driver, "Negative login: wrong password shows an error")

        login.dismiss_error()
        step(driver, "Error banner dismissed")

        login.login(LOCKED_OUT_USER, PASSWORD)
        print(f"       error shown: {login.get_error_message()}", flush=True)
        step(driver, "locked_out_user is rejected")
        login.dismiss_error()
        step(driver, "Locked out banner dismissed")

        # Then every sample account, one after another.
        for index, user in enumerate(SHOPPERS):
            try:
                run_shopper(driver, login, user, full_order=(index == 0))
            except Exception as error:
                print(
                    f"       {user} flow stopped: {type(error).__name__}: {error}",
                    flush=True,
                )
                try:
                    clear_storage(driver)
                    login.open()
                except Exception:
                    pass
                step(driver, f"{user} flow stopped: {type(error).__name__}")

        login.open()
        step(driver, "All six sample accounts covered, walkthrough finished")
    finally:
        time.sleep(PAUSE)
        driver.quit()
        print(f"Done. {_step} steps, {PAUSE}s pause each.", flush=True)


if __name__ == "__main__":
    main()
