"""Common browser actions shared by every page object.

Every page class (LoginPage, InventoryPage, CartPage, ...) inherits from
BasePage, so the low-level Selenium calls live in one place. The retry
helpers exist because headless Chrome sometimes drops clicks and keyboard
input on this site; each helper checks that the action really worked
before moving on.
"""

from selenium.common.exceptions import (
    StaleElementReferenceException,
    TimeoutException,
)
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config.config import DEFAULT_TIMEOUT


class BasePage:
    """Shared browser actions inherited by every page object."""

    def __init__(self, driver):
        """Store the browser and create a reusable WebDriverWait."""
        self.driver = driver
        self.wait = WebDriverWait(driver, DEFAULT_TIMEOUT)

    def open(self, url):
        """Open a URL in the browser."""
        self.driver.get(url)

    def find(self, locator):
        """Wait until the element exists in the page and return it."""
        return self.wait.until(EC.presence_of_element_located(locator))

    def find_all(self, locator):
        """Wait until at least one matching element exists and return all."""
        return self.wait.until(EC.presence_of_all_elements_located(locator))

    def find_now(self, locator):
        """Return matching elements immediately, without waiting.

        Used when an empty list is a valid answer, for example counting
        the items in an empty cart.
        """
        return self.driver.find_elements(*locator)

    def click(self, locator):
        """Wait until the element can be clicked, then click it once."""
        self.wait.until(EC.element_to_be_clickable(locator)).click()

    def _wait_for_effect(self, condition, timeout):
        """Return True if the condition becomes true within the timeout."""
        try:
            WebDriverWait(self.driver, timeout).until(condition)
            return True
        except TimeoutException:
            return False

    def click_and_wait(self, locator, condition, timeout=5, attempts=3):
        """Click until the expected effect appears, retrying a dropped click.

        A native click can be dropped while the page is still hydrating its
        JavaScript handlers. When the effect does not appear, re-check, then
        invoke the element's own click handler before retrying.
        """
        last_error = None
        for _ in range(attempts):
            # 1. Try a normal mouse click.
            self.wait.until(EC.element_to_be_clickable(locator)).click()
            if self._wait_for_effect(condition, timeout):
                return
            # 2. Give a slow page one more second before trying again.
            if self._wait_for_effect(condition, 1):
                return
            # 3. Fall back to calling the element's click handler in JavaScript.
            try:
                self.js_click(locator)
                if self._wait_for_effect(condition, timeout):
                    return
            except (TimeoutException, StaleElementReferenceException) as error:
                last_error = error
        raise last_error or TimeoutException(
            f"The click on {locator} registered no visible effect"
        )

    def js_click(self, locator):
        """Invoke the element's own click handler.

        Used for the fixed header and slide-out menu links: synthetic mouse
        clicks at the top of a headless window can be dropped before React
        handles them, while calling click() on the element always fires the
        page's own handler.
        """
        element = self.wait.until(EC.presence_of_element_located(locator))
        self.driver.execute_script("arguments[0].click();", element)

    def type(self, locator, text, attempts=4):
        """Type into a field, then read the value back.

        Headless Chrome can drop keyboard input on re-rendered form fields.
        When that happens the value is set through the field's own input
        handler so the page state still updates as if the text was typed.
        """
        for _ in range(attempts):
            try:
                element = self.wait.until(EC.visibility_of_element_located(locator))
                element.clear()
                if text:
                    element.send_keys(text)
                # Read the field back to check that every character arrived.
                if (element.get_attribute("value") or "") == text:
                    return
                self.js_set_value(locator, text)
                if self._wait_for_value(locator, text):
                    return
            except StaleElementReferenceException:
                # The field was redrawn; wait for the new one and try again.
                continue

    def js_set_value(self, locator, text):
        """Set a field's value with JavaScript and fire its input event.

        The browser's native value setter is used (instead of
        element.value = text) so React treats the change exactly like
        real keyboard input.
        """
        element = self.wait.until(EC.presence_of_element_located(locator))
        self.driver.execute_script(
            "const el = arguments[0], v = arguments[1];"
            "const setter = Object.getOwnPropertyDescriptor("
            "window.HTMLInputElement.prototype, 'value').set;"
            "setter.call(el, v);"
            "el.dispatchEvent(new Event('input', {bubbles: true}));",
            element,
            text,
        )

    def _wait_for_value(self, locator, text, timeout=1):
        """Return True if the field shows `text` within the timeout."""
        try:
            WebDriverWait(self.driver, timeout, poll_frequency=0.05).until(
                lambda d: (
                    d.find_element(*locator).get_attribute("value") or ""
                ) == text
            )
            return True
        except TimeoutException:
            return False

    def get_text(self, locator):
        """Wait for the element to be visible and return its text."""
        return self.wait.until(EC.visibility_of_element_located(locator)).text

    def get_texts(self, locator):
        """Wait for all matching elements and return their texts as a list."""
        return [element.text for element in self.find_all(locator)]

    def is_visible(self, locator, timeout=DEFAULT_TIMEOUT):
        """Return True if the element is visible within the timeout."""
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.visibility_of_element_located(locator)
            )
            return True
        except TimeoutException:
            return False

    def is_present(self, locator, timeout=DEFAULT_TIMEOUT):
        """Return True if the element exists in the page within the timeout."""
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located(locator)
            )
            return True
        except TimeoutException:
            return False

    def wait_for_url(self, fragment, timeout=DEFAULT_TIMEOUT):
        """Wait until the browser URL contains the given fragment."""
        self.wait.until(EC.url_contains(fragment))

    def current_url(self):
        """Return the address the browser is currently on."""
        return self.driver.current_url
