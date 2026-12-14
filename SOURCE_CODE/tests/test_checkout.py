import pytest
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

from config.config import (
    CUSTOMER_FIRST_NAME,
    CUSTOMER_LAST_NAME,
    CUSTOMER_POSTAL_CODE,
    ERROR_USER,
    PASSWORD,
    STANDARD_USER,
)
from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage

BACKPACK = "Sauce Labs Backpack"


def go_to_checkout_information(driver, user=STANDARD_USER):
    login = LoginPage(driver)
    login.open()
    login.login(user, PASSWORD)
    inventory = InventoryPage(driver)
    inventory.add_to_cart(BACKPACK)
    inventory.open_cart()
    CartPage(driver).checkout()
    return CheckoutPage(driver)


@pytest.mark.checkout
@pytest.mark.smoke
def test_tc_chk_001_valid_information_proceeds_to_overview(driver):
    """TC-CHK-001: valid customer information opens the checkout overview."""
    checkout = go_to_checkout_information(driver)
    checkout.fill_information(CUSTOMER_FIRST_NAME, CUSTOMER_LAST_NAME, CUSTOMER_POSTAL_CODE)
    checkout.continue_checkout()
    assert "checkout-step-two.html" in driver.current_url


@pytest.mark.checkout
@pytest.mark.negative
@pytest.mark.parametrize(
    "first_name,last_name,postal_code,expected_error",
    [
        ("", "Estrera", "6000", "First Name is required"),
        ("Sabian", "", "6000", "Last Name is required"),
        ("Sabian", "Estrera", "", "Postal Code is required"),
        ("", "", "", "First Name is required"),
    ],
    ids=[
        "TC-CHK-002-empty-first-name",
        "TC-CHK-003-empty-last-name",
        "TC-CHK-004-empty-postal-code",
        "TC-CHK-005-all-fields-empty",
    ],
)
def test_tc_chk_002_to_005_required_field_validation(
    driver, first_name, last_name, postal_code, expected_error
):
    """TC-CHK-002..005: each required field is validated with its own message."""
    checkout = go_to_checkout_information(driver)
    checkout.fill_information(first_name, last_name, postal_code)
    checkout.continue_checkout()
    assert expected_error in checkout.get_error_message()
    assert "checkout-step-one.html" in driver.current_url


@pytest.mark.checkout
@pytest.mark.data
def test_tc_chk_006_numeric_postal_code_is_accepted(driver):
    """TC-CHK-006: a numeric postal code is accepted by the form."""
    checkout = go_to_checkout_information(driver)
    checkout.fill_information("Sabian", "Estrera", "6000")
    checkout.continue_checkout()
    assert "checkout-step-two.html" in driver.current_url


@pytest.mark.checkout
def test_tc_chk_007_cancel_returns_to_cart(driver):
    """TC-CHK-007: Cancel on the information page returns to the cart."""
    checkout = go_to_checkout_information(driver)
    checkout.cancel()
    assert "cart.html" in driver.current_url
    assert CartPage(driver).is_loaded()


@pytest.mark.checkout
@pytest.mark.ui
def test_tc_chk_008_validation_error_can_be_dismissed(driver):
    """TC-CHK-008: the required field error banner can be closed."""
    checkout = go_to_checkout_information(driver)
    checkout.fill_information("", "Estrera", "6000")
    checkout.continue_checkout()
    assert checkout.is_error_present()
    checkout.dismiss_error()
    assert not checkout.is_error_present(timeout=2)


@pytest.mark.checkout
@pytest.mark.ui
def test_tc_chk_009_checkout_page_title(driver):
    """TC-CHK-009: the information page is titled Checkout: Your Information."""
    checkout = go_to_checkout_information(driver)
    assert checkout.get_page_title() == "Checkout: Your Information"


@pytest.mark.checkout
@pytest.mark.data
def test_tc_chk_010_names_with_spaces_are_accepted(driver):
    """TC-CHK-010: a first name with a space is accepted."""
    checkout = go_to_checkout_information(driver)
    checkout.fill_information("Sabian John", "Estrera", "6000")
    checkout.continue_checkout()
    assert "checkout-step-two.html" in driver.current_url


@pytest.mark.checkout
@pytest.mark.defect_probe
def test_tc_chk_011_error_user_can_continue_checkout(driver):
    """TC-CHK-011: Continue should advance error_user with valid information."""
    checkout = go_to_checkout_information(driver, user=ERROR_USER)
    checkout.fill_information(CUSTOMER_FIRST_NAME, CUSTOMER_LAST_NAME, CUSTOMER_POSTAL_CODE)
    checkout.click((By.ID, "continue"))
    try:
        WebDriverWait(driver, 3).until(
            lambda d: "checkout-step-two.html" in d.current_url
        )
    except TimeoutException:
        pass
    assert "checkout-step-two.html" in driver.current_url, (
        "Continue did not open the overview for error_user"
    )
