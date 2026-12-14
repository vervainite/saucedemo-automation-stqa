"""Checkout overview and order completion tests (TC-OVR-001..007, TC-ORD-001..006).

The overview tests check the order summary page (item list, subtotal,
tax, total, payment and shipping). The order tests complete a purchase
and check the confirmation page and the cart state after the order.
"""

import pytest

from config.config import (
    CUSTOMER_FIRST_NAME,
    CUSTOMER_LAST_NAME,
    CUSTOMER_POSTAL_CODE,
    EXPECTED_PRODUCTS,
    PASSWORD,
    STANDARD_USER,
    TAX_RATE,
)
from pages.cart_page import CartPage
from pages.checkout_page import CheckoutCompletePage, CheckoutPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage
from pages.overview_page import OverviewPage

BACKPACK = "Sauce Labs Backpack"
BIKE_LIGHT = "Sauce Labs Bike Light"
TWO_ITEMS = [BACKPACK, BIKE_LIGHT]


def login_inventory(driver):
    """Log in as standard_user and return the InventoryPage."""
    login = LoginPage(driver)
    login.open()
    login.login(STANDARD_USER, PASSWORD)
    return InventoryPage(driver)


def go_to_overview(driver, names=None):
    """Log in, add the given products, and fill checkout to reach the overview."""
    names = names or TWO_ITEMS
    inventory = login_inventory(driver)
    for name in names:
        inventory.add_to_cart(name)
    inventory.open_cart()
    CartPage(driver).checkout()
    checkout = CheckoutPage(driver)
    checkout.fill_information(CUSTOMER_FIRST_NAME, CUSTOMER_LAST_NAME, CUSTOMER_POSTAL_CODE)
    checkout.continue_checkout()
    return OverviewPage(driver)


@pytest.mark.overview
def test_tc_ovr_001_checkout_item_list(driver):
    """TC-OVR-001: the overview lists the items that were in the cart."""
    overview = go_to_overview(driver)
    assert overview.is_loaded()
    assert overview.get_item_names() == TWO_ITEMS


@pytest.mark.overview
@pytest.mark.data
def test_tc_ovr_002_item_total(driver):
    """TC-OVR-002: the item total equals the sum of the product prices."""
    overview = go_to_overview(driver)
    expected = sum(EXPECTED_PRODUCTS[name] for name in TWO_ITEMS)
    # approx allows a half-cent rounding difference on the displayed amount.
    assert overview.get_subtotal() == pytest.approx(expected, abs=0.01)


@pytest.mark.overview
@pytest.mark.data
def test_tc_ovr_003_tax_calculation(driver):
    """TC-OVR-003: the tax is 8 percent of the item total."""
    overview = go_to_overview(driver)
    subtotal = overview.get_subtotal()
    assert overview.get_tax() == pytest.approx(subtotal * TAX_RATE, abs=0.01)


@pytest.mark.overview
@pytest.mark.data
def test_tc_ovr_004_final_total(driver):
    """TC-OVR-004: the total equals the item total plus tax."""
    overview = go_to_overview(driver)
    expected = overview.get_subtotal() + overview.get_tax()
    assert overview.get_total() == pytest.approx(expected, abs=0.01)


@pytest.mark.overview
def test_tc_ovr_005_cancel_returns_to_inventory(driver):
    """TC-OVR-005: Cancel on the overview returns to the inventory."""
    overview = go_to_overview(driver)
    overview.cancel()
    assert "inventory.html" in driver.current_url
    assert InventoryPage(driver).is_loaded()


@pytest.mark.overview
def test_tc_ovr_006_finish_completes_order(driver):
    """TC-OVR-006: Finish opens the order confirmation page."""
    overview = go_to_overview(driver)
    overview.finish_order()
    assert "checkout-complete.html" in driver.current_url


@pytest.mark.overview
@pytest.mark.ui
def test_tc_ovr_007_payment_and_shipping_information(driver):
    """TC-OVR-007: the overview shows payment and shipping details."""
    overview = go_to_overview(driver)
    assert overview.get_payment_info() == "SauceCard #31337"
    assert overview.get_shipping_info() == "Free Pony Express Delivery!"


@pytest.mark.order
@pytest.mark.smoke
def test_tc_ord_001_complete_successful_transaction(driver):
    """TC-ORD-001: a full purchase ends on the confirmation page."""
    # Walk through the whole purchase: login, add item, cart, checkout, finish.
    inventory = login_inventory(driver)
    inventory.add_to_cart(BACKPACK)
    inventory.open_cart()
    CartPage(driver).checkout()
    checkout = CheckoutPage(driver)
    checkout.fill_information(CUSTOMER_FIRST_NAME, CUSTOMER_LAST_NAME, CUSTOMER_POSTAL_CODE)
    checkout.continue_checkout()
    OverviewPage(driver).finish_order()
    complete = CheckoutCompletePage(driver)
    assert complete.is_loaded()
    assert complete.get_page_title() == "Checkout: Complete!"


@pytest.mark.order
@pytest.mark.ui
def test_tc_ord_002_success_message(driver):
    """TC-ORD-002: the confirmation page thanks the user for the order."""
    overview = go_to_overview(driver)
    overview.finish_order()
    complete = CheckoutCompletePage(driver)
    assert complete.get_header_text() == "Thank you for your order!"


@pytest.mark.order
def test_tc_ord_003_back_home_returns_to_inventory(driver):
    """TC-ORD-003: Back Home on the confirmation page returns to the inventory."""
    overview = go_to_overview(driver)
    overview.finish_order()
    CheckoutCompletePage(driver).back_home()
    assert "inventory.html" in driver.current_url
    assert InventoryPage(driver).is_loaded()


@pytest.mark.order
def test_tc_ord_006_cart_is_cleared_after_order(driver):
    """TC-ORD-006: the cart badge disappears after a completed order."""
    overview = go_to_overview(driver)
    overview.finish_order()
    assert not overview.has_cart_badge()
