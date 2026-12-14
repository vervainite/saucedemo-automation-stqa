from selenium.webdriver.common.by import By

from pages.base_page import BasePage


class CheckoutPage(BasePage):
    FIRST_NAME = (By.ID, "first-name")
    LAST_NAME = (By.ID, "last-name")
    POSTAL_CODE = (By.ID, "postal-code")
    CONTINUE_BUTTON = (By.ID, "continue")
    CANCEL_BUTTON = (By.ID, "cancel")
    ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")
    ERROR_CLOSE_BUTTON = (By.CSS_SELECTOR, ".error-button")
    PAGE_TITLE = (By.CLASS_NAME, "title")

    def is_loaded(self):
        return "checkout-step-one.html" in self.current_url()

    def get_page_title(self):
        return self.get_text(self.PAGE_TITLE)

    _filled = None

    def fill_information(self, first_name, last_name, postal_code):
        self._filled = (first_name, last_name, postal_code)
        self.type(self.FIRST_NAME, first_name)
        self.type(self.LAST_NAME, last_name)
        self.type(self.POSTAL_CODE, postal_code)

    @staticmethod
    def _continue_finished(driver):
        if "checkout-step-two.html" in driver.current_url:
            return True
        return len(driver.find_elements(By.CSS_SELECTOR, "[data-test='error']")) > 0

    def continue_checkout(self):
        for _ in range(3):
            self.click_and_wait(self.CONTINUE_BUTTON, self._continue_finished)
            if "checkout-step-two.html" in self.current_url():
                return
            filled = self._filled or ("", "", "")
            if not all(filled) or not self.is_error_present(timeout=1):
                return
            self.fill_information(*filled)

    def cancel(self):
        self.click_and_wait(self.CANCEL_BUTTON, lambda d: "cart.html" in d.current_url)

    def get_error_message(self):
        return self.get_text(self.ERROR_MESSAGE)

    def is_error_present(self, timeout=2):
        return self.is_present(self.ERROR_MESSAGE, timeout=timeout)

    @staticmethod
    def _error_gone(driver):
        return len(driver.find_elements(By.CSS_SELECTOR, "[data-test='error']")) == 0

    def dismiss_error(self):
        self.click_and_wait(self.ERROR_CLOSE_BUTTON, self._error_gone)


class CheckoutCompletePage(BasePage):
    PAGE_TITLE = (By.CLASS_NAME, "title")
    COMPLETE_HEADER = (By.CLASS_NAME, "complete-header")
    COMPLETE_TEXT = (By.CLASS_NAME, "complete-text")
    BACK_HOME_BUTTON = (By.ID, "back-to-products")
    PONY_IMAGE = (By.CLASS_NAME, "pony_express")

    def is_loaded(self):
        return "checkout-complete.html" in self.current_url()

    def get_page_title(self):
        return self.get_text(self.PAGE_TITLE)

    def get_header_text(self):
        return self.get_text(self.COMPLETE_HEADER)

    def get_confirmation_text(self):
        return self.get_text(self.COMPLETE_TEXT)

    def back_home(self):
        self.click_and_wait(
            self.BACK_HOME_BUTTON,
            lambda d: "inventory.html" in d.current_url,
        )
