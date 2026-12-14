from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.common.by import By

from pages.base_page import BasePage
from utilities.helpers import parse_price


class CartPage(BasePage):
    PAGE_TITLE = (By.CLASS_NAME, "title")
    CART_ITEMS = (By.CLASS_NAME, "cart_item")
    ITEM_NAMES = (By.CLASS_NAME, "inventory_item_name")
    ITEM_PRICES = (By.CLASS_NAME, "inventory_item_price")
    QUANTITIES = (By.CLASS_NAME, "cart_quantity")
    CART_BADGE = (By.CLASS_NAME, "shopping_cart_badge")
    CONTINUE_SHOPPING_BUTTON = (By.ID, "continue-shopping")
    CHECKOUT_BUTTON = (By.ID, "checkout")

    @staticmethod
    def _item_xpath(name):
        return (
            "//div[@class='cart_item']"
            f"[.//*[contains(@class,'inventory_item_name') and normalize-space(text())='{name}']]"
        )

    def is_loaded(self):
        return "cart.html" in self.current_url() and self.get_page_title() == "Your Cart"

    def get_page_title(self):
        return self.get_text(self.PAGE_TITLE)

    def get_item_count(self):
        return len(self.find_now(self.CART_ITEMS))

    def get_item_names(self):
        names = []
        for element in self.find_now(self.ITEM_NAMES):
            try:
                names.append(element.text)
            except StaleElementReferenceException:
                continue
        return names

    def get_item_price_texts(self):
        return [element.text for element in self.find_now(self.ITEM_PRICES)]

    def get_item_prices(self):
        return [parse_price(text) for text in self.get_item_price_texts()]

    def get_quantities(self):
        return [element.text for element in self.find_now(self.QUANTITIES)]

    def is_empty(self):
        return self.get_item_count() == 0

    def has_cart_badge(self):
        return len(self.find_now(self.CART_BADGE)) > 0

    def remove_item(self, name):
        self.click_and_wait(
            (By.XPATH, self._item_xpath(name) + "//button[starts-with(@data-test,'remove')]"),
            lambda _: name not in self.get_item_names(),
        )

    def remove_all_items(self, names):
        for name in names:
            self.remove_item(name)
        self.wait.until(lambda _: self.get_item_count() == 0)

    def continue_shopping(self):
        self.click_and_wait(
            self.CONTINUE_SHOPPING_BUTTON,
            lambda d: "inventory.html" in d.current_url,
        )

    def checkout(self):
        self.click_and_wait(
            self.CHECKOUT_BUTTON,
            lambda d: "checkout-step-one.html" in d.current_url,
        )
