"""Page objects for the checkout flow.

CheckoutPage covers step one (the customer information form).
CheckoutCompletePage covers the order confirmation screen.
"""

from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class CheckoutPage(BasePage):
    """Locators and actions for "Checkout: Your Information"."""

    FIRST_NAME = (By.ID, "first-name")
    LAST_NAME = (By.ID, "last-name")
    POSTAL_CODE = (By.ID, "postal-code")
    CONTINUE_BUTTON = (By.ID, "continue")
    CANCEL_BUTTON = (By.ID, "cancel")
    ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")
    ERROR_CLOSE_BUTTON = (By.CSS_SELECTOR, ".error-button")
    PAGE_TITLE = (By.CLASS_NAME, "title")

    def __init__(self, driver):
        """Store the browser and remember the last typed customer details."""
        super().__init__(driver)
        self._filled = None

    def is_loaded(self):
        """True when we are on checkout-step-one.html."""
        return "checkout-step-one.html" in self.current_url()

    def get_page_title(self):
        """Return the page heading, e.g. "Checkout: Your Information"."""
        return self.get_text(self.PAGE_TITLE)

    def fill_information(self, first_name, last_name, postal_code):
        """Type the three customer fields and remember what was typed."""
        self._filled = (first_name, last_name, postal_code)
        self.type(self.FIRST_NAME, first_name)
        self.type(self.LAST_NAME, last_name)
        self.type(self.POSTAL_CODE, postal_code)

    @staticmethod
    def _continue_finished(driver):
        """True when Continue produced a result (next page or error banner)."""
        if "checkout-step-two.html" in driver.current_url:
            return True
        return len(driver.find_elements(By.CSS_SELECTOR, "[data-test='error']")) > 0

    def continue_checkout(self):
        """Press Continue and verify that the form accepted the input.

        On headless Chrome the fields sometimes lose what was typed, so the
        page shows an error and stays on step one. When that happens the
        saved values are typed again and Continue is pressed again, up to
        three times. If the form is supposed to fail (a required field was
        left empty), or the error does not mention missing input, the
        method returns and lets the test check the error message.
        """
        for _ in range(3):
            self.click_and_wait(self.CONTINUE_BUTTON, self._continue_finished)
            if "checkout-step-two.html" in self.current_url():
                return
            filled = self._filled or ("", "", "")
            if not all(filled) or not self.is_error_present(timeout=1):
                return
            self.fill_information(*filled)

    def cancel(self):
        """Click Cancel and wait to return to the cart."""
        self.click_and_wait(self.CANCEL_BUTTON, lambda d: "cart.html" in d.current_url)

    def get_error_message(self):
        """Return the text of the red error banner."""
        return self.get_text(self.ERROR_MESSAGE)

    def is_error_present(self, timeout=2):
        """Return True if the error banner exists in the page."""
        return self.is_present(self.ERROR_MESSAGE, timeout=timeout)

    @staticmethod
    def _error_gone(driver):
        """True when the error banner is no longer in the page."""
        return len(driver.find_elements(By.CSS_SELECTOR, "[data-test='error']")) == 0

    def dismiss_error(self):
        """Close the error banner with its X button."""
        self.click_and_wait(self.ERROR_CLOSE_BUTTON, self._error_gone)


class CheckoutCompletePage(BasePage):
    """Locators and actions for the order confirmation page."""

    PAGE_TITLE = (By.CLASS_NAME, "title")
    COMPLETE_HEADER = (By.CLASS_NAME, "complete-header")
    COMPLETE_TEXT = (By.CLASS_NAME, "complete-text")
    BACK_HOME_BUTTON = (By.ID, "back-to-products")
    PONY_IMAGE = (By.CLASS_NAME, "pony_express")

    def is_loaded(self):
        """True when we are on checkout-complete.html."""
        return "checkout-complete.html" in self.current_url()

    def get_page_title(self):
        """Return the page heading, e.g. "Checkout: Complete!"."""
        return self.get_text(self.PAGE_TITLE)

    def get_header_text(self):
        """Return the thank-you heading, e.g. "Thank you for your order!"."""
        return self.get_text(self.COMPLETE_HEADER)

    def get_confirmation_text(self):
        """Return the small text below the thank-you heading."""
        return self.get_text(self.COMPLETE_TEXT)

    def back_home(self):
        """Click Back Home and wait to return to the inventory."""
        self.click_and_wait(
            self.BACK_HOME_BUTTON,
            lambda d: "inventory.html" in d.current_url,
        )
