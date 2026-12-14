"""Page object for the product inventory page (inventory.html)."""

from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.select import Select
from selenium.webdriver.support.ui import WebDriverWait

from pages.base_page import BasePage
from utilities.helpers import parse_price


class InventoryPage(BasePage):
    """Locators and actions for the product grid, sorting and side menu."""

    PAGE_TITLE = (By.CLASS_NAME, "title")
    PRODUCTS = (By.CLASS_NAME, "inventory_item")
    PRODUCT_NAMES = (By.CLASS_NAME, "inventory_item_name")
    PRODUCT_PRICES = (By.CLASS_NAME, "inventory_item_price")
    PRODUCT_IMAGES = (By.CSS_SELECTOR, ".inventory_item_img img")
    CART_BADGE = (By.CLASS_NAME, "shopping_cart_badge")
    CART_LINK = (By.CLASS_NAME, "shopping_cart_link")
    SORT_DROPDOWN = (By.CLASS_NAME, "product_sort_container")
    MENU_BUTTON = (By.ID, "react-burger-menu-btn")
    MENU_SIDEBAR = (By.CLASS_NAME, "bm-menu")
    LOGOUT_LINK = (By.ID, "logout_sidebar_link")
    RESET_LINK = (By.ID, "reset_sidebar_link")
    DETAIL_NAME = (By.CLASS_NAME, "inventory_details_name")

    @staticmethod
    def _card_xpath(name):
        """XPath for the product card whose title is exactly `name`.

        The product name is the only stable way to find "its" card,
        because the cards have no unique ids.
        """
        return (
            "//div[@class='inventory_item']"
            f"[.//*[contains(@class,'inventory_item_name') "
            f"and normalize-space(text())='{name}']]"
        )

    def _card_button_xpath(self, name, prefix=None):
        """XPath for a button in a card, optionally filtered by data-test prefix."""
        xpath = self._card_xpath(name) + "//button"
        if prefix:
            xpath += f"[starts-with(@data-test,'{prefix}')]"
        return xpath

    def is_loaded(self):
        """True when we are on inventory.html and the title says Products."""
        return (
            "inventory.html" in self.current_url()
            and self.get_page_title() == "Products"
        )

    def get_page_title(self):
        """Return the page heading, e.g. "Products"."""
        return self.get_text(self.PAGE_TITLE)

    def get_product_count(self):
        """Return how many product cards are shown."""
        return len(self.find_all(self.PRODUCTS))

    def get_product_names(self):
        """Return the product names in the order they appear."""
        return self.get_texts(self.PRODUCT_NAMES)

    def get_product_prices(self):
        """Return the product prices as numbers, in page order."""
        return [parse_price(text) for text in self.get_texts(self.PRODUCT_PRICES)]

    def get_products(self):
        """Return a dict of product name -> price for the whole grid."""
        products = {}
        for card in self.find_all(self.PRODUCTS):
            name = card.find_element(By.CLASS_NAME, "inventory_item_name").text
            price_text = card.find_element(
                By.CLASS_NAME, "inventory_item_price"
            ).text
            products[name] = parse_price(price_text)
        return products

    def get_product_image_sources(self):
        """Return the image URL (src) of every product."""
        return [
            img.get_attribute("src") for img in self.find_all(self.PRODUCT_IMAGES)
        ]

    def get_product_image_alts(self):
        """Return the alt text of every product image."""
        return [
            img.get_attribute("alt") for img in self.find_all(self.PRODUCT_IMAGES)
        ]

    def get_button_text(self, name):
        """Return the text ("Add to cart" or "Remove") of a product's button."""
        return self.find((By.XPATH, self._card_button_xpath(name))).text

    def add_to_cart(self, name):
        """Click "Add to cart" on a product card and wait for "Remove"."""
        self.click_and_wait(
            (By.XPATH, self._card_button_xpath(name, "add-to-cart")),
            lambda _: (self._card_button_test_id(name) or "").startswith("remove"),
        )

    def remove_from_cart(self, name):
        """Click "Remove" on a product card and wait for "Add to cart"."""
        self.click_and_wait(
            (By.XPATH, self._card_button_xpath(name, "remove")),
            lambda _: (
                self._card_button_test_id(name) or ""
            ).startswith("add-to-cart"),
        )

    def _card_button_test_id(self, name):
        """Return the data-test value of a card's button, or None if missing."""
        buttons = self.driver.find_elements(By.XPATH, self._card_button_xpath(name))
        return buttons[0].get_attribute("data-test") if buttons else None

    def get_cart_badge_count(self):
        """Return the cart badge number, or 0 when the badge is not shown."""
        badges = self.driver.find_elements(*self.CART_BADGE)
        if not badges:
            return 0
        try:
            return int(badges[0].text)
        except StaleElementReferenceException:
            # The badge was redrawn while we read it; treat as 0 and let
            # the wait loop poll again.
            return 0

    def wait_for_badge_count(self, expected, timeout=10):
        """Wait until the cart badge equals `expected` and return that number."""
        WebDriverWait(self.driver, timeout).until(
            lambda _: self.get_cart_badge_count() == expected
        )
        return self.get_cart_badge_count()

    def has_cart_badge(self):
        """True when the cart badge is visible (the cart has items)."""
        return len(self.driver.find_elements(*self.CART_BADGE)) > 0

    def sort_by(self, value):
        """Pick a sort option: az, za, lohi or hilo."""
        Select(self.find(self.SORT_DROPDOWN)).select_by_value(value)

    def wait_for_sorted(self, expected, timeout=10):
        """Wait until the product names match the expected order."""
        WebDriverWait(self.driver, timeout).until(
            lambda _: self.get_product_names() == expected
        )

    def wait_for_sorted_prices(self, expected, timeout=10):
        """Wait until the product prices match the expected order."""
        WebDriverWait(self.driver, timeout).until(
            lambda _: self.get_product_prices() == expected
        )

    def open_product(self, name):
        """Click a product name to open its detail page."""
        name_xpath = (
            self._card_xpath(name)
            + "//*[contains(@class,'inventory_item_name')]"
        )
        self.click_and_wait(
            (By.XPATH, name_xpath),
            lambda d: "inventory-item.html" in d.current_url,
        )

    def open_cart(self):
        """Open the cart through the header cart icon."""
        self.js_click(self.CART_LINK)
        self.wait_for_url("cart.html")

    def open_menu(self):
        """Open the burger side menu and wait for the logout link to show."""
        self.js_click(self.MENU_BUTTON)
        WebDriverWait(self.driver, 10).until(
            lambda d: d.find_element(By.ID, "logout_sidebar_link").is_displayed()
        )

    def logout(self):
        """Open the menu, click Logout and wait until we leave the inventory."""
        self.open_menu()
        self.js_click(self.LOGOUT_LINK)
        WebDriverWait(self.driver, 10).until(
            lambda d: "inventory" not in d.current_url
        )

    def menu_logout_visible(self):
        """True when the Logout link in the side menu is visible."""
        return self.is_visible(self.LOGOUT_LINK, timeout=5)
