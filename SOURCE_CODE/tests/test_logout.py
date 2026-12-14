"""Logout and session protection tests (TC-ORD-004, TC-ORD-005, TC-ORD-007)."""

import pytest
from selenium.webdriver.support.ui import WebDriverWait

from config.config import BASE_URL, INVENTORY_URL, PASSWORD, STANDARD_USER
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage


def login_inventory(driver):
    """Log in as standard_user and return the InventoryPage."""
    login = LoginPage(driver)
    login.open()
    login.login(STANDARD_USER, PASSWORD)
    return InventoryPage(driver)


@pytest.mark.logout
def test_tc_ord_004_logout_returns_to_login_page(driver):
    """TC-ORD-004: logging out from the menu returns to the login page."""
    inventory = login_inventory(driver)
    inventory.logout()
    login = LoginPage(driver)
    assert login.is_loaded()
    assert driver.current_url.rstrip("/") == BASE_URL.rstrip("/")


@pytest.mark.logout
def test_tc_ord_005_inventory_is_protected_after_logout(driver):
    """TC-ORD-005: opening the inventory URL after logout is denied."""
    inventory = login_inventory(driver)
    inventory.logout()
    # Try to open the protected inventory page directly after logging out.
    driver.get(INVENTORY_URL)
    login = LoginPage(driver)
    WebDriverWait(driver, 10).until(lambda d: login.is_error_present(timeout=1))
    assert "when you are logged in" in login.get_error_message()
    assert "inventory.html" not in driver.current_url


@pytest.mark.logout
@pytest.mark.ui
def test_tc_ord_007_sidebar_shows_logout_link(driver):
    """TC-ORD-007: the sidebar menu exposes the logout link."""
    inventory = login_inventory(driver)
    inventory.open_menu()
    assert inventory.menu_logout_visible()
    assert inventory.is_visible(inventory.RESET_LINK)
