"""Watchable presentation layer for visible pytest runs.

When HEADLESS is false (the default), conftest installs this layer so every
test has the same look as the defense demo: pages fade in, a teal cursor dot
and highlight ring glide to each target, a caption banner names each step,
and every step pauses 1.5 seconds. Headless runs skip all of it and stay
fast.

Both delays can be overridden with environment variables:
  set DEMO_PAUSE=1.5        pause in seconds after every step (default 1.5)
  set DEMO_TYPE_DELAY=0.06  delay in seconds between typed characters
"""

import os
import re
import time

from selenium.common.exceptions import (
    StaleElementReferenceException,
    TimeoutException,
)
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from pages.base_page import BasePage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage

PAUSE = float(os.getenv("DEMO_PAUSE", "1.5"))
TYPE_DELAY = float(os.getenv("DEMO_TYPE_DELAY", "0.06"))

# JavaScript injected into every new page BEFORE the page scripts run:
# - adds the fade-in animation on page load,
# - adds the visible cursor dot (#demo-cursor) and highlight ring (#demo-ring),
# - exposes window.__demoPoint(element) which moves the cursor to an element,
# - exposes window.__demoBanner(label) which draws the step caption banner and
#   remembers the last caption so it is restored after a page change.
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

    window.__demoBanner = function (label) {
      if (!document.body) return;
      var banner = document.getElementById('demo-banner');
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
      try {
        sessionStorage.setItem('demo-banner-text', label);
      } catch (e) {}
    };

    document.addEventListener('DOMContentLoaded', function () {
      document.body.animate(
        [{ opacity: 0 }, { opacity: 1 }],
        { duration: 450, easing: 'ease-out' }
      );
      try {
        var saved = sessionStorage.getItem('demo-banner-text');
        if (saved) window.__demoBanner(saved);
      } catch (e) {}
    });
  }

  install();
})();
"""

# JavaScript that draws or updates the dark step caption banner (#demo-banner).
BANNER_JS = """
const label = arguments[0];
if (window.__demoBanner) {
  window.__demoBanner(label);
} else {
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
}
"""

SORT_LABELS = {
    "az": "Name (A to Z)",
    "za": "Name (Z to A)",
    "lohi": "Price (low to high)",
    "hilo": "Price (high to low)",
}

URL_LABELS = (
    ("inventory-item.html", "open product detail page"),
    ("inventory.html", "open inventory page"),
    ("cart.html", "open cart page"),
    ("checkout-step-one.html", "open checkout information page"),
    ("checkout-step-two.html", "open checkout overview page"),
    ("checkout-complete.html", "open order complete page"),
)

_step = 0
_test_code = ""
_last_caption = ""
_installed = False


def begin_test(node):
    """Reset the step counter and remember the current test's case code."""
    global _step, _test_code, _last_caption
    _step = 0
    _test_code = ""
    _last_caption = ""
    func = getattr(node, "function", None) or getattr(node, "obj", None)
    doc = (getattr(func, "__doc__", "") or "").strip()
    match = re.match(r"(TC-[A-Z0-9]+-\d+(?:\.\.\d+)?)", doc)
    if match:
        _test_code = match.group(1)


def _caption(label):
    global _step
    _step += 1
    prefix = f"{_test_code}: " if _test_code else ""
    return f"Step {_step:02d}  |  {prefix}{label}"


def _show(driver, caption, pause=True):
    global _last_caption
    _last_caption = caption
    try:
        driver.execute_script(BANNER_JS, caption)
    except Exception:
        pass
    if pause:
        time.sleep(PAUSE)


def _refresh(driver):
    """Put the last caption back after an action that changed the page."""
    if _last_caption:
        try:
            driver.execute_script(BANNER_JS, _last_caption)
        except Exception:
            pass


def _wait_loaded(driver):
    try:
        WebDriverWait(driver, 5, poll_frequency=0.05).until(
            lambda d: d.execute_script("return document.readyState") == "complete"
        )
    except Exception:
        pass


def _url_label(url):
    if not url or url.rstrip("/") == "https://www.saucedemo.com":
        return "open login page"
    for fragment, label in URL_LABELS:
        if fragment in url:
            return label
    return "open page"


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


def _describe(driver, locator):
    """Return a short human name for the element behind a locator."""
    try:
        element = driver.find_element(*locator)
        tag = (element.tag_name or "").lower()
        if tag == "input":
            for attribute in ("placeholder", "value", "aria-label", "id", "name"):
                value = (element.get_attribute(attribute) or "").strip()
                if value:
                    return value[:40]
        else:
            value = (element.get_attribute("aria-label") or "").strip()
            if value:
                return value[:40]
            text = " ".join((element.text or "").split())
            if text and text not in ("×", "x", "✕"):
                return text[:40]
            if tag == "button":
                value = (element.get_attribute("value") or "").strip()
                if value:
                    return value[:40]
            for attribute in ("placeholder", "id", "name", "data-test"):
                value = (element.get_attribute(attribute) or "").strip()
                if value:
                    return value[:40]
    except Exception:
        pass
    raw = (
        str(locator[1])
        if isinstance(locator, (tuple, list)) and len(locator) > 1
        else str(locator)
    )
    raw = raw.strip(".#").replace("_", " ").replace("-", " ").strip()
    return raw[:40] or "element"


# Keep the original page object methods, then replace them with smooth
# wrappers, the same way the defense demo does.
_original_open = BasePage.open
_original_click = BasePage.click
_original_click_and_wait = BasePage.click_and_wait
_original_js_click = BasePage.js_click
_original_type = BasePage.type
_original_login_open = LoginPage.open
_original_sort_by = InventoryPage.sort_by


def _smooth_open(self, url):
    """Open a URL, then caption and pause."""
    _original_open(self, url)
    _wait_loaded(self.driver)
    _show(self.driver, _caption(_url_label(url)))


def _smooth_login_open(self):
    """Open the SauceDemo login page, then caption and pause."""
    _original_login_open(self)
    _wait_loaded(self.driver)
    _show(self.driver, _caption(_url_label(self.driver.current_url)))


def _smooth_click(self, locator):
    """Glide the cursor to the target, caption the step, pause, then click."""
    _glide(self.driver, locator)
    _show(self.driver, _caption(f'click "{_describe(self.driver, locator)}"'))
    result = _original_click(self, locator)
    _refresh(self.driver)
    return result


def _smooth_click_and_wait(self, locator, condition, timeout=5, attempts=3):
    """Glide, caption and pause, then do the normal click and wait."""
    _glide(self.driver, locator)
    _show(self.driver, _caption(f'click "{_describe(self.driver, locator)}"'))
    result = _original_click_and_wait(self, locator, condition, timeout, attempts)
    _refresh(self.driver)
    return result


def _smooth_js_click(self, locator):
    """Glide, caption and pause, then do the normal JavaScript click."""
    _glide(self.driver, locator)
    _show(self.driver, _caption(f'click "{_describe(self.driver, locator)}"'))
    result = _original_js_click(self, locator)
    _refresh(self.driver)
    return result


def _smooth_type(self, locator, text, attempts=4):
    """Glide to a field, caption the step, pause, then type one character
    at a time with a small pause and the same read-back retries as before."""
    _glide(self.driver, locator)
    _show(self.driver, _caption(f'type into "{_describe(self.driver, locator)}"'))
    for _ in range(attempts):
        try:
            element = self.wait.until(EC.visibility_of_element_located(locator))
            element.clear()
            if text:
                for character in text:
                    element.send_keys(character)
                    time.sleep(TYPE_DELAY)
            if (element.get_attribute("value") or "") == text:
                _refresh(self.driver)
                return
            self.js_set_value(locator, text)
            if self._wait_for_value(locator, text):
                _refresh(self.driver)
                return
        except StaleElementReferenceException:
            continue
    _refresh(self.driver)


def _smooth_sort_by(self, value):
    """Glide to the sort dropdown, caption the step, pause, then sort."""
    locator = InventoryPage.SORT_DROPDOWN
    _glide(self.driver, locator)
    pretty = SORT_LABELS.get(value, value)
    _show(self.driver, _caption(f'select sort option "{pretty}"'))
    result = _original_sort_by(self, value)
    _refresh(self.driver)
    return result


def install():
    """Replace the page object actions with the smooth captioned versions."""
    global _installed
    if _installed:
        return
    BasePage.open = _smooth_open
    BasePage.click = _smooth_click
    BasePage.click_and_wait = _smooth_click_and_wait
    BasePage.js_click = _smooth_js_click
    BasePage.type = _smooth_type
    LoginPage.open = _smooth_login_open
    InventoryPage.sort_by = _smooth_sort_by
    _installed = True


def hold():
    """Keep the final state on screen briefly before the browser closes."""
    time.sleep(PAUSE)
