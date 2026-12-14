"""Page object for the shopping cart page (cart.html)."""

from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.common.by import By

from pages.base_page import BasePage
from utilities.helpers import parse_price


class CartPage(BasePage):
    """Locators and actions for the list of items in the cart."""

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
        """XPath for the cart row whose product title is exactly `name`."""
        return (
            "//div[@class='cart_item']"
            f"[.//*[contains(@class,'inventory_item_name') "
            f"and normalize-space(text())='{name}']]"
        )

    def is_loaded(self):
        """True when we are on cart.html and the title says Your Cart."""
        return (
            "cart.html" in self.current_url()
            and self.get_page_title() == "Your Cart"
        )

    def get_page_title(self):
        """Return the page heading, e.g. "Your Cart"."""
        return self.get_text(self.PAGE_TITLE)

    def get_item_count(self):
        """Return how many product rows are in the cart."""
        return len(self.find_now(self.CART_ITEMS))

    def get_item_names(self):
        """Return the names of the products in the cart."""
        names = []
        for element in self.find_now(self.ITEM_NAMES):
            try:
                names.append(element.text)
            except StaleElementReferenceException:
                # The row was redrawn while we read it; skip that row.
                continue
        return names

    def get_item_price_texts(self):
        """Return the price labels as shown, e.g. ["$29.99"]."""
        return [element.text for element in self.find_now(self.ITEM_PRICES)]

    def get_item_prices(self):
        """Return the cart prices as numbers."""
        return [parse_price(text) for text in self.get_item_price_texts()]

    def get_quantities(self):
        """Return the quantity text of each row, e.g. ["1", "1"]."""
        return [element.text for element in self.find_now(self.QUANTITIES)]

    def is_empty(self):
        """True when the cart has no product rows."""
        return self.get_item_count() == 0

    def has_cart_badge(self):
        """True when the cart badge is visible (the cart has items)."""
        return len(self.find_now(self.CART_BADGE)) > 0

    def remove_item(self, name):
        """Click Remove on one row and wait until that product disappears."""
        self.click_and_wait(
            (By.XPATH, self._item_xpath(name) + "//button[starts-with(@data-test,'remove')]"),
            lambda _: name not in self.get_item_names(),
        )

    def remove_all_items(self, names):
        """Remove every given product and wait until the cart is empty."""
        for name in names:
            self.remove_item(name)
        self.wait.until(lambda _: self.get_item_count() == 0)

    def continue_shopping(self):
        """Click Continue Shopping and wait to return to the inventory."""
        self.click_and_wait(
            self.CONTINUE_SHOPPING_BUTTON,
            lambda d: "inventory.html" in d.current_url,
        )

    def checkout(self):
        """Click Checkout and wait for the customer information page."""
        self.click_and_wait(
            self.CHECKOUT_BUTTON,
            lambda d: "checkout-step-one.html" in d.current_url,
        )
