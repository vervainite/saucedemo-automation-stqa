"""Checkout information form tests (TC-CHK-001 to TC-CHK-013).

TC-CHK-001..010 check the normal standard_user form flow.
TC-CHK-011..013 are defect probes for the error_user and problem_user
accounts; see the inventory test file for how probes work.
"""

import pytest
from selenium.webdriver.common.by import By

from config.config import (
    CUSTOMER_FIRST_NAME,
    CUSTOMER_LAST_NAME,
    CUSTOMER_POSTAL_CODE,
    ERROR_USER,
    PASSWORD,
    PROBLEM_USER,
    STANDARD_USER,
)
from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage

BACKPACK = "Sauce Labs Backpack"


def go_to_checkout_information(driver, user=STANDARD_USER):
    """Log in as `user`, add the Backpack and open the checkout form."""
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
    # The ids are the names shown in the HTML report for each input set.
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
    # One test function covers four official test cases; each row leaves a
    # different field empty and expects the matching error message.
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
def test_tc_chk_011_error_user_blank_last_name_should_not_advance(driver):
    """TC-CHK-011: Continue should stay on the form when the Last Name is empty."""
    # Defect probe: expected to fail because error_user never fills in the
    # Last Name field, yet Continue still moves to the overview page.
    checkout = go_to_checkout_information(driver, user=ERROR_USER)
    checkout.fill_information(CUSTOMER_FIRST_NAME, CUSTOMER_LAST_NAME, CUSTOMER_POSTAL_CODE)
    # Press Continue and wait until either the overview opens or an error
    # banner appears (the two possible outcomes of the click).
    checkout.click_and_wait(
        checkout.CONTINUE_BUTTON,
        lambda d: "checkout-step-two.html" in d.current_url
        or len(d.find_elements(By.CSS_SELECTOR, "[data-test='error']")) > 0,
    )
    assert "checkout-step-one.html" in driver.current_url, (
        "Continue advanced to the overview even though error_user left Last Name empty"
    )


@pytest.mark.checkout
@pytest.mark.defect_probe
def test_tc_chk_012_error_user_last_name_accepts_input(driver):
    """TC-CHK-012: the Last Name field should keep the typed name for error_user."""
    # Defect probe: expected to fail because the Last Name field of
    # error_user stays empty after typing, while First Name and Postal Code
    # accept their values.
    checkout = go_to_checkout_information(driver, user=ERROR_USER)
    checkout.fill_information(
        CUSTOMER_FIRST_NAME, CUSTOMER_LAST_NAME, CUSTOMER_POSTAL_CODE
    )
    first_name = driver.find_element(*checkout.FIRST_NAME).get_attribute("value")
    last_name = driver.find_element(*checkout.LAST_NAME).get_attribute("value")
    postal_code = driver.find_element(*checkout.POSTAL_CODE).get_attribute("value")
    assert first_name == CUSTOMER_FIRST_NAME, (
        f"error_user First Name field shows {first_name!r}"
    )
    assert postal_code == CUSTOMER_POSTAL_CODE, (
        f"error_user Postal Code field shows {postal_code!r}"
    )
    assert last_name == CUSTOMER_LAST_NAME, (
        f"error_user Last Name field shows {last_name!r} after typing {CUSTOMER_LAST_NAME!r}"
    )


@pytest.mark.checkout
@pytest.mark.defect_probe
def test_tc_chk_013_problem_user_checkout_keeps_typed_information(driver):
    """TC-CHK-013: the checkout form should keep the typed customer information for problem_user."""
    # Defect probe: expected to fail because problem_user shifts the typed
    # text into the wrong fields (First Name shows Estrera, Last Name is empty).
    checkout = go_to_checkout_information(driver, user=PROBLEM_USER)
    checkout.fill_information(CUSTOMER_FIRST_NAME, CUSTOMER_LAST_NAME, CUSTOMER_POSTAL_CODE)
    values = [
        driver.find_element(*checkout.FIRST_NAME).get_attribute("value"),
        driver.find_element(*checkout.LAST_NAME).get_attribute("value"),
        driver.find_element(*checkout.POSTAL_CODE).get_attribute("value"),
    ]
    assert values == [CUSTOMER_FIRST_NAME, CUSTOMER_LAST_NAME, CUSTOMER_POSTAL_CODE], (
        f"problem_user checkout form shows {values} after typing the customer information"
    )
