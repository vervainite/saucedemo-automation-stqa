"""Page object for the checkout overview page (checkout-step-two.html)."""

from selenium.webdriver.common.by import By

from pages.base_page import BasePage
from utilities.helpers import parse_price


class OverviewPage(BasePage):
    """Locators and actions for the order summary before finishing."""

    PAGE_TITLE = (By.CLASS_NAME, "title")
    ITEM_NAMES = (By.CLASS_NAME, "inventory_item_name")
    SUBTOTAL_LABEL = (By.CLASS_NAME, "summary_subtotal_label")
    TAX_LABEL = (By.CLASS_NAME, "summary_tax_label")
    TOTAL_LABEL = (By.CLASS_NAME, "summary_total_label")
    PAYMENT_INFO = (By.CSS_SELECTOR, "[data-test='payment-info-value']")
    SHIPPING_INFO = (By.CSS_SELECTOR, "[data-test='shipping-info-value']")
    FINISH_BUTTON = (By.ID, "finish")
    CANCEL_BUTTON = (By.ID, "cancel")

    def is_loaded(self):
        """True when we are on checkout-step-two.html."""
        return "checkout-step-two.html" in self.current_url()

    def get_page_title(self):
        """Return the page heading, e.g. "Checkout: Overview"."""
        return self.get_text(self.PAGE_TITLE)

    def get_item_names(self):
        """Return the names of the items listed in the order summary."""
        return [element.text for element in self.find_now(self.ITEM_NAMES)]

    def get_subtotal(self):
        """Return the item total as a number."""
        return parse_price(self.get_text(self.SUBTOTAL_LABEL))

    def get_tax(self):
        """Return the tax amount as a number."""
        return parse_price(self.get_text(self.TAX_LABEL))

    def get_total(self):
        """Return the final total as a number."""
        return parse_price(self.get_text(self.TOTAL_LABEL))

    def get_payment_info(self):
        """Return the payment card line, e.g. "SauceCard #31337"."""
        return self.get_text(self.PAYMENT_INFO)

    def get_shipping_info(self):
        """Return the shipping line, e.g. "Free Pony Express Delivery!"."""
        return self.get_text(self.SHIPPING_INFO)

    def finish_order(self):
        """Click Finish and wait for the confirmation page."""
        self.click_and_wait(
            self.FINISH_BUTTON,
            lambda d: "checkout-complete.html" in d.current_url,
        )

    def cancel(self):
        """Click Cancel and wait to return to the inventory."""
        self.click_and_wait(
            self.CANCEL_BUTTON,
            lambda d: "inventory.html" in d.current_url,
        )

    def has_cart_badge(self):
        """True when the header cart badge is still visible."""
        return (
            len(self.driver.find_elements(By.CLASS_NAME, "shopping_cart_badge")) > 0
        )
