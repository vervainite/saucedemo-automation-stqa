"""Page object for the SauceDemo login page (https://www.saucedemo.com/)."""

from selenium.webdriver.common.by import By

from config.config import BASE_URL
from pages.base_page import BasePage


class LoginPage(BasePage):
    """Locators and actions for the login screen."""

    # Locators: (how to find the element, what to look for).
    USERNAME = (By.NAME, "user-name")
    PASSWORD = (By.NAME, "password")
    LOGIN_BUTTON = (By.ID, "login-button")
    ERROR_MESSAGE = (By.CSS_SELECTOR, "[data-test='error']")
    ERROR_CLOSE_BUTTON = (By.CSS_SELECTOR, ".error-button")
    LOGIN_LOGO = (By.CLASS_NAME, "login_logo")
    ACCEPTED_USERNAMES = (By.CLASS_NAME, "login_credentials")
    PASSWORD_HINT = (By.CLASS_NAME, "login_password")

    def open(self):
        """Load the login page."""
        self.driver.get(BASE_URL)

    @staticmethod
    def _login_finished(driver):
        """True when the login attempt produced a result (success or error)."""
        if "inventory.html" in driver.current_url:
            return True
        return len(driver.find_elements(By.CSS_SELECTOR, "[data-test='error']")) > 0

    def login(self, username, password, timeout=5):
        """Type the credentials and press Login.

        The timeout is longer for slow accounts such as
        performance_glitch_user.
        """
        self.type(self.USERNAME, username)
        self.type(self.PASSWORD, password)
        self.click_and_wait(self.LOGIN_BUTTON, self._login_finished, timeout=timeout)

    def get_error_message(self):
        """Return the text of the red error banner."""
        return self.get_text(self.ERROR_MESSAGE)

    def is_error_displayed(self):
        """Return True if the error banner is visible."""
        return self.is_visible(self.ERROR_MESSAGE, timeout=5)

    def is_error_present(self, timeout=2):
        """Return True if the error banner exists in the page."""
        return self.is_present(self.ERROR_MESSAGE, timeout=timeout)

    def dismiss_error(self):
        """Close the error banner with its X button."""
        self.click_and_wait(self.ERROR_CLOSE_BUTTON, self._error_gone)

    @staticmethod
    def _error_gone(driver):
        """True when the error banner is no longer in the page."""
        return len(driver.find_elements(By.CSS_SELECTOR, "[data-test='error']")) == 0

    def is_loaded(self):
        """True when the login button is on screen."""
        return self.is_visible(self.LOGIN_BUTTON)
