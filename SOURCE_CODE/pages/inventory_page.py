from selenium.common.exceptions import StaleElementReferenceException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.select import Select
from selenium.webdriver.support.ui import WebDriverWait

from pages.base_page import BasePage
from utilities.helpers import parse_price


class InventoryPage(BasePage):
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
        return (
            "//div[@class='inventory_item']"
            f"[.//*[contains(@class,'inventory_item_name') and normalize-space(text())='{name}']]"
        )

    def _card_button_xpath(self, name, prefix=None):
        xpath = self._card_xpath(name) + "//button"
        if prefix:
            xpath += f"[starts-with(@data-test,'{prefix}')]"
        return xpath

    def is_loaded(self):
        return "inventory.html" in self.current_url() and self.get_page_title() == "Products"

    def get_page_title(self):
        return self.get_text(self.PAGE_TITLE)

    def get_product_count(self):
        return len(self.find_all(self.PRODUCTS))

    def get_product_names(self):
        return self.get_texts(self.PRODUCT_NAMES)

    def get_product_prices(self):
        return [parse_price(text) for text in self.get_texts(self.PRODUCT_PRICES)]

    def get_products(self):
        products = {}
        for card in self.find_all(self.PRODUCTS):
            name = card.find_element(By.CLASS_NAME, "inventory_item_name").text
            price = parse_price(card.find_element(By.CLASS_NAME, "inventory_item_price").text)
            products[name] = price
        return products

    def get_product_image_sources(self):
        return [img.get_attribute("src") for img in self.find_all(self.PRODUCT_IMAGES)]

    def get_product_image_alts(self):
        return [img.get_attribute("alt") for img in self.find_all(self.PRODUCT_IMAGES)]

    def get_button_text(self, name):
        return self.find((By.XPATH, self._card_button_xpath(name))).text

    def add_to_cart(self, name):
        self.click_and_wait(
            (By.XPATH, self._card_button_xpath(name, "add-to-cart")),
            lambda _: (self._card_button_test_id(name) or "").startswith("remove"),
        )

    def remove_from_cart(self, name):
        self.click_and_wait(
            (By.XPATH, self._card_button_xpath(name, "remove")),
            lambda _: (self._card_button_test_id(name) or "").startswith("add-to-cart"),
        )

    def _card_button_test_id(self, name):
        buttons = self.driver.find_elements(By.XPATH, self._card_button_xpath(name))
        return buttons[0].get_attribute("data-test") if buttons else None

    def get_cart_badge_count(self):
        badges = self.driver.find_elements(*self.CART_BADGE)
        if not badges:
            return 0
        try:
            return int(badges[0].text)
        except StaleElementReferenceException:
            return 0

    def wait_for_badge_count(self, expected, timeout=10):
        WebDriverWait(self.driver, timeout).until(
            lambda _: self.get_cart_badge_count() == expected
        )
        return self.get_cart_badge_count()

    def has_cart_badge(self):
        return len(self.driver.find_elements(*self.CART_BADGE)) > 0

    def sort_by(self, value):
        Select(self.find(self.SORT_DROPDOWN)).select_by_value(value)

    def wait_for_sorted(self, expected, timeout=10):
        WebDriverWait(self.driver, timeout).until(
            lambda _: self.get_product_names() == expected
        )

    def wait_for_sorted_prices(self, expected, timeout=10):
        WebDriverWait(self.driver, timeout).until(
            lambda _: self.get_product_prices() == expected
        )

    def open_product(self, name):
        self.click_and_wait(
            (By.XPATH, self._card_xpath(name) + "//*[contains(@class,'inventory_item_name')]"),
            lambda d: "inventory-item.html" in d.current_url,
        )

    def open_cart(self):
        self.js_click(self.CART_LINK)
        self.wait_for_url("cart.html")

    def open_menu(self):
        self.js_click(self.MENU_BUTTON)
        WebDriverWait(self.driver, 10).until(
            lambda d: d.find_element(By.ID, "logout_sidebar_link").is_displayed()
        )

    def logout(self):
        self.open_menu()
        self.js_click(self.LOGOUT_LINK)
        WebDriverWait(self.driver, 10).until(
            lambda d: "inventory" not in d.current_url
        )

    def menu_logout_visible(self):
        return self.is_visible(self.LOGOUT_LINK, timeout=5)
