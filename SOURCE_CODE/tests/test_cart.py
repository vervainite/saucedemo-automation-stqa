"""Shopping cart tests (TC-CART-001 to TC-CART-015).

TC-CART-001..013 check the normal standard_user cart flow.
TC-CART-014 and TC-CART-015 are defect probes for the error_user and
visual_user accounts; see the inventory test file for how probes work.
"""

import pytest
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

from config.config import (
    ERROR_USER,
    EXPECTED_PRODUCTS,
    PASSWORD,
    STANDARD_USER,
    VISUAL_USER,
)
from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage

BACKPACK = "Sauce Labs Backpack"
BIKE_LIGHT = "Sauce Labs Bike Light"
ONESIE = "Sauce Labs Onesie"


def login_inventory(driver, user=STANDARD_USER):
    """Log in as `user` and return the InventoryPage for the product grid."""
    login = LoginPage(driver)
    login.open()
    login.login(user, PASSWORD)
    return InventoryPage(driver)


def login_add_to_cart(driver, names, user=STANDARD_USER):
    """Log in as `user`, add each product in `names`, then open the cart."""
    inventory = login_inventory(driver, user)
    for name in names:
        inventory.add_to_cart(name)
    inventory.open_cart()
    return CartPage(driver)


@pytest.mark.cart
def test_tc_cart_001_open_empty_shopping_cart(driver):
    """TC-CART-001: opening the cart from the inventory shows the cart page."""
    inventory = login_inventory(driver)
    inventory.open_cart()
    cart = CartPage(driver)
    assert cart.is_loaded()
    assert cart.get_item_count() == 0
    assert not cart.has_cart_badge()


@pytest.mark.cart
@pytest.mark.smoke
def test_tc_cart_002_selected_product_is_displayed(driver):
    """TC-CART-002: a product added from the inventory appears in the cart."""
    cart = login_add_to_cart(driver, [BACKPACK])
    assert cart.get_item_names() == [BACKPACK]
    assert cart.has_cart_badge()


@pytest.mark.cart
@pytest.mark.data
def test_tc_cart_003_product_price_is_correct(driver):
    """TC-CART-003: the cart shows the inventory price of the product."""
    cart = login_add_to_cart(driver, [BACKPACK])
    assert cart.get_item_price_texts() == ["$29.99"]
    assert cart.get_item_prices() == [EXPECTED_PRODUCTS[BACKPACK]]


@pytest.mark.cart
def test_tc_cart_004_remove_product_from_cart(driver):
    """TC-CART-004: removing a product leaves the other item in the cart."""
    cart = login_add_to_cart(driver, [BACKPACK, ONESIE])
    cart.remove_item(BACKPACK)
    assert cart.get_item_names() == [ONESIE]


@pytest.mark.cart
def test_tc_cart_005_remove_all_products_empties_cart(driver):
    """TC-CART-005: removing every product empties the cart and hides the badge."""
    cart = login_add_to_cart(driver, [BACKPACK, ONESIE])
    cart.remove_all_items(cart.get_item_names())
    assert cart.is_empty()
    assert not cart.has_cart_badge()


@pytest.mark.cart
def test_tc_cart_006_continue_shopping_returns_to_inventory(driver):
    """TC-CART-006: Continue Shopping returns to the inventory page."""
    cart = login_add_to_cart(driver, [BACKPACK])
    cart.continue_shopping()
    assert "inventory.html" in driver.current_url
    assert InventoryPage(driver).is_loaded()


@pytest.mark.cart
def test_tc_cart_007_proceed_to_checkout(driver):
    """TC-CART-007: Checkout opens the checkout information page."""
    cart = login_add_to_cart(driver, [BACKPACK])
    cart.checkout()
    assert "checkout-step-one.html" in driver.current_url
    assert CheckoutPage(driver).is_loaded()


@pytest.mark.cart
def test_tc_cart_008_badge_persists_across_pages(driver):
    """TC-CART-008: the cart badge keeps the item count while browsing."""
    cart = login_add_to_cart(driver, [BACKPACK, BIKE_LIGHT])
    cart.continue_shopping()
    inventory = InventoryPage(driver)
    assert inventory.wait_for_badge_count(2) == 2
    # Reloading the inventory should keep the same badge count.
    driver.refresh()
    assert inventory.wait_for_badge_count(2) == 2


@pytest.mark.cart
def test_tc_cart_009_multiple_products_are_listed(driver):
    """TC-CART-009: three added products are all listed in the cart."""
    cart = login_add_to_cart(driver, [BACKPACK, BIKE_LIGHT, ONESIE])
    assert cart.get_item_count() == 3
    assert sorted(cart.get_item_names()) == sorted([BACKPACK, BIKE_LIGHT, ONESIE])


@pytest.mark.cart
@pytest.mark.data
def test_tc_cart_010_product_quantities(driver):
    """TC-CART-010: each cart line shows a quantity of 1."""
    cart = login_add_to_cart(driver, [BACKPACK, ONESIE])
    assert cart.get_quantities() == ["1", "1"]


@pytest.mark.cart
@pytest.mark.ui
def test_tc_cart_011_cart_page_title(driver):
    """TC-CART-011: the cart page is titled Your Cart."""
    cart = login_add_to_cart(driver, [BACKPACK])
    assert cart.get_page_title() == "Your Cart"


@pytest.mark.cart
@pytest.mark.ui
def test_tc_cart_012_checkout_button_visible(driver):
    """TC-CART-012: the Checkout button is visible on the cart page."""
    cart = login_add_to_cart(driver, [BACKPACK])
    assert cart.is_visible(cart.CHECKOUT_BUTTON)
    assert cart.is_visible(cart.CONTINUE_SHOPPING_BUTTON)


@pytest.mark.cart
@pytest.mark.data
def test_tc_cart_013_prices_match_inventory(driver):
    """TC-CART-013: the cart prices match the catalogue for each product."""
    cart = login_add_to_cart(driver, [BACKPACK, ONESIE])
    expected = [EXPECTED_PRODUCTS[BACKPACK], EXPECTED_PRODUCTS[ONESIE]]
    assert cart.get_item_prices() == expected


@pytest.mark.cart
@pytest.mark.defect_probe
def test_tc_cart_014_error_user_can_add_to_cart(driver):
    """TC-CART-014: error_user can add a product and see it in the cart."""
    # Defect probe that passes: error_user can still add a product.
    cart = login_add_to_cart(driver, [BACKPACK], user=ERROR_USER)
    assert cart.get_item_names() == [BACKPACK]
    assert cart.has_cart_badge()


@pytest.mark.cart
@pytest.mark.defect_probe
def test_tc_cart_015_visual_user_checkout_button_position(driver):
    """TC-CART-015: the Checkout button should sit on the same row as Continue Shopping."""
    # Defect probe: expected to fail because visual_user moves the Checkout
    # button above the item list (y=0) instead of next to Continue Shopping.
    # rect["y"] is the distance from the top of the page in pixels.
    cart = login_add_to_cart(driver, [BACKPACK], user=VISUAL_USER)
    checkout = cart.find(cart.CHECKOUT_BUTTON).rect
    continue_button = cart.find(cart.CONTINUE_SHOPPING_BUTTON).rect
    assert abs(checkout["y"] - continue_button["y"]) <= 20, (
        f"Checkout button sits at y={checkout['y']}, Continue Shopping at y={continue_button['y']}"
    )
