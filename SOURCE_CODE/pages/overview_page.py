from selenium.webdriver.common.by import By

from pages.base_page import BasePage
from utilities.helpers import parse_price


class OverviewPage(BasePage):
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
        return "checkout-step-two.html" in self.current_url()

    def get_page_title(self):
        return self.get_text(self.PAGE_TITLE)

    def get_item_names(self):
        return [element.text for element in self.find_now(self.ITEM_NAMES)]

    def get_subtotal(self):
        return parse_price(self.get_text(self.SUBTOTAL_LABEL))

    def get_tax(self):
        return parse_price(self.get_text(self.TAX_LABEL))

    def get_total(self):
        return parse_price(self.get_text(self.TOTAL_LABEL))

    def get_payment_info(self):
        return self.get_text(self.PAYMENT_INFO)

    def get_shipping_info(self):
        return self.get_text(self.SHIPPING_INFO)

    def finish_order(self):
        self.click_and_wait(
            self.FINISH_BUTTON,
            lambda d: "checkout-complete.html" in d.current_url,
        )

    def cancel(self):
        self.click_and_wait(
            self.CANCEL_BUTTON,
            lambda d: "inventory.html" in d.current_url,
        )

    def has_cart_badge(self):
        return len(self.driver.find_elements(By.CLASS_NAME, "shopping_cart_badge")) > 0
