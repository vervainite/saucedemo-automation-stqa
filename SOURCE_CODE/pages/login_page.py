from selenium.webdriver.common.by import By

from config.config import BASE_URL
from pages.base_page import BasePage


class LoginPage(BasePage):
    USERNAME = (By.NAME, "user-name")
    PASSWORD = (By.NAME, "password")
    LOGIN_BUTTON = (By.ID, "login-button")
    ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")
    ERROR_CLOSE_BUTTON = (By.CSS_SELECTOR, ".error-button")
    LOGIN_LOGO = (By.CLASS_NAME, "login_logo")
    ACCEPTED_USERNAMES = (By.CLASS_NAME, "login_credentials")
    PASSWORD_HINT = (By.CLASS_NAME, "login_password")

    def open(self):
        self.driver.get(BASE_URL)

    @staticmethod
    def _login_finished(driver):
        if "inventory.html" in driver.current_url:
            return True
        return len(driver.find_elements(By.CSS_SELECTOR, "[data-test='error']")) > 0

    def login(self, username, password, timeout=5):
        self.type(self.USERNAME, username)
        self.type(self.PASSWORD, password)
        self.click_and_wait(self.LOGIN_BUTTON, self._login_finished, timeout=timeout)

    def get_error_message(self):
        return self.get_text(self.ERROR_MESSAGE)

    def is_error_displayed(self):
        return self.is_visible(self.ERROR_MESSAGE, timeout=5)

    def is_error_present(self, timeout=2):
        return self.is_present(self.ERROR_MESSAGE, timeout=timeout)

    def dismiss_error(self):
        self.click_and_wait(self.ERROR_CLOSE_BUTTON, self._error_gone)

    @staticmethod
    def _error_gone(driver):
        return len(driver.find_elements(By.CSS_SELECTOR, "[data-test='error']")) == 0

    def is_loaded(self):
        return self.is_visible(self.LOGIN_BUTTON)
