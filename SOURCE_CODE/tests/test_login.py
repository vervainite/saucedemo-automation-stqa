"""Login tests (TC-LOGIN-001 to TC-LOGIN-014).

Every test opens the login page in a fresh browser (the `driver` fixture),
performs one login scenario and checks what the user sees. Markers such as
`login`, `smoke`, `negative` and `ui` group the tests so a subset can be
run with, for example, `pytest -m smoke`.
"""

import pytest

from config.config import (
    LOCKED_OUT_USER,
    PASSWORD,
    PERFORMANCE_GLITCH_USER,
    PROBLEM_USER,
    STANDARD_USER,
    VISUAL_USER,
)
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage


def open_login(driver):
    """Open the SauceDemo login page and return the LoginPage object."""
    page = LoginPage(driver)
    page.open()
    return page


@pytest.mark.login
@pytest.mark.smoke
def test_tc_login_001_valid_credentials_redirect_to_inventory(driver):
    """TC-LOGIN-001: valid credentials redirect the user to the inventory page."""
    page = open_login(driver)
    page.login(STANDARD_USER, PASSWORD)
    assert "inventory.html" in driver.current_url


@pytest.mark.login
@pytest.mark.negative
@pytest.mark.parametrize(
    "username,password,expected_error",
    [
        ("invalid_user", PASSWORD, "Username and password do not match"),
        (STANDARD_USER, "wrong_password", "Username and password do not match"),
        ("", PASSWORD, "Username is required"),
        (STANDARD_USER, "", "Password is required"),
    ],
    # The ids are the names shown in the HTML report for each input set.
    ids=[
        "TC-LOGIN-002-invalid-username",
        "TC-LOGIN-003-invalid-password",
        "TC-LOGIN-004-empty-username",
        "TC-LOGIN-005-empty-password",
    ],
)
def test_tc_login_002_to_005_invalid_credentials_are_rejected(
    driver, username, password, expected_error
):
    """TC-LOGIN-002..005: invalid or missing credentials show the matching error."""
    # One test function covers four official test cases; pytest runs it
    # once per row above and checks the error message for each row.
    page = open_login(driver)
    page.login(username, password)
    assert expected_error in page.get_error_message()
    assert "inventory.html" not in driver.current_url


@pytest.mark.login
@pytest.mark.negative
def test_tc_login_006_locked_out_user_is_rejected(driver):
    """TC-LOGIN-006: the locked out account displays the locked out error."""
    page = open_login(driver)
    page.login(LOCKED_OUT_USER, PASSWORD)
    assert "Sorry, this user has been locked out" in page.get_error_message()


@pytest.mark.login
@pytest.mark.negative
def test_tc_login_007_both_fields_empty_show_validation_error(driver):
    """TC-LOGIN-007: submitting both fields empty displays a validation error."""
    page = open_login(driver)
    page.login("", "")
    assert "Username is required" in page.get_error_message()


@pytest.mark.login
@pytest.mark.ui
def test_tc_login_008_login_page_shows_expected_ui(driver):
    """TC-LOGIN-008: the login page shows the logo, fields, button and credentials."""
    page = open_login(driver)
    assert page.is_visible(page.LOGIN_LOGO)
    assert page.is_visible(page.USERNAME)
    assert page.is_visible(page.PASSWORD)
    assert page.is_visible(page.LOGIN_BUTTON)
    assert page.is_visible(page.ACCEPTED_USERNAMES)
    assert page.is_visible(page.PASSWORD_HINT)


@pytest.mark.login
@pytest.mark.ui
def test_tc_login_009_error_message_can_be_dismissed(driver):
    """TC-LOGIN-009: the error banner can be closed with its close button."""
    page = open_login(driver)
    page.login("invalid_user", PASSWORD)
    assert page.is_error_displayed()
    page.dismiss_error()
    assert not page.is_error_present(timeout=2)


@pytest.mark.login
@pytest.mark.ui
def test_tc_login_010_password_field_is_masked(driver):
    """TC-LOGIN-010: the password input masks typed characters."""
    page = open_login(driver)
    assert page.find(page.PASSWORD).get_attribute("type") == "password"


@pytest.mark.login
def test_tc_login_011_problem_user_can_log_in(driver):
    """TC-LOGIN-011: problem_user logs in and reaches the inventory page."""
    page = open_login(driver)
    page.login(PROBLEM_USER, PASSWORD)
    assert "inventory.html" in driver.current_url


@pytest.mark.login
@pytest.mark.ui
def test_tc_login_012_login_page_title(driver):
    """TC-LOGIN-012: the login page browser title is Swag Labs."""
    open_login(driver)
    assert driver.title == "Swag Labs"


@pytest.mark.login
def test_tc_login_013_performance_glitch_user_can_log_in(driver):
    """TC-LOGIN-013: performance_glitch_user logs in, only slower."""
    page = open_login(driver)
    # This account is slow on purpose, so give the login a 30 second wait.
    page.login(PERFORMANCE_GLITCH_USER, PASSWORD, timeout=30)
    assert "inventory.html" in driver.current_url


@pytest.mark.login
def test_tc_login_014_visual_user_can_log_in(driver):
    """TC-LOGIN-014: visual_user logs in and reaches the inventory page."""
    page = open_login(driver)
    page.login(VISUAL_USER, PASSWORD)
    assert "inventory.html" in driver.current_url
    assert InventoryPage(driver).get_page_title() == "Products"
