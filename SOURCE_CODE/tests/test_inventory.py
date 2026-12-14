"""Inventory tests (TC-PROD-001 to TC-PROD-021).

TC-PROD-001..015 test the normal standard_user flow on the products page.
TC-PROD-016..021 are defect probes: they assert how the page SHOULD behave
for the problem_user and visual_user accounts. Where SauceDemo has a real
bug these tests fail on purpose, and the failure hook in conftest.py saves
the screenshot that is attached to the bug report.
"""

import pytest
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

from config.config import (
    EXPECTED_PRODUCTS,
    PASSWORD,
    PROBLEM_USER,
    STANDARD_USER,
    VISUAL_USER,
)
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


@pytest.mark.inventory
@pytest.mark.smoke
def test_tc_prod_001_inventory_page_loads(driver):
    """TC-PROD-001: logging in shows the products page."""
    page = login_inventory(driver)
    assert page.is_loaded()
    assert page.get_page_title() == "Products"


@pytest.mark.inventory
def test_tc_prod_002_product_count(driver):
    """TC-PROD-002: the inventory lists the six expected products."""
    page = login_inventory(driver)
    assert page.get_product_count() == 6


@pytest.mark.inventory
@pytest.mark.data
def test_tc_prod_003_product_names(driver):
    """TC-PROD-003: every product name matches the expected catalogue."""
    page = login_inventory(driver)
    assert sorted(page.get_product_names()) == sorted(EXPECTED_PRODUCTS.keys())


@pytest.mark.inventory
@pytest.mark.data
def test_tc_prod_004_product_prices(driver):
    """TC-PROD-004: every product shows the correct price."""
    page = login_inventory(driver)
    assert page.get_products() == EXPECTED_PRODUCTS


@pytest.mark.inventory
def test_tc_prod_005_add_one_product_updates_badge(driver):
    """TC-PROD-005: adding one product shows a cart badge of 1."""
    page = login_inventory(driver)
    page.add_to_cart(BACKPACK)
    assert page.wait_for_badge_count(1) == 1


@pytest.mark.inventory
def test_tc_prod_006_add_multiple_products_updates_badge(driver):
    """TC-PROD-006: adding three products shows a cart badge of 3."""
    page = login_inventory(driver)
    for name in (BACKPACK, BIKE_LIGHT, ONESIE):
        page.add_to_cart(name)
    assert page.wait_for_badge_count(3) == 3


@pytest.mark.inventory
def test_tc_prod_007_remove_product_updates_badge(driver):
    """TC-PROD-007: removing a product from the grid updates the badge."""
    page = login_inventory(driver)
    page.add_to_cart(BACKPACK)
    page.add_to_cart(ONESIE)
    page.remove_from_cart(BACKPACK)
    assert page.wait_for_badge_count(1) == 1
    assert page.get_button_text(BACKPACK) == "Add to cart"


@pytest.mark.inventory
def test_tc_prod_008_sort_products_a_to_z(driver):
    """TC-PROD-008: sorting A to Z lists products alphabetically."""
    page = login_inventory(driver)
    names = page.get_product_names()
    # Sort Z to A first so the next A to Z sort visibly changes the order.
    page.sort_by("za")
    page.wait_for_sorted(sorted(names, reverse=True))
    page.sort_by("az")
    page.wait_for_sorted(sorted(names))
    assert page.get_product_names() == sorted(names)


@pytest.mark.inventory
def test_tc_prod_009_sort_products_z_to_a(driver):
    """TC-PROD-009: sorting Z to A lists products in reverse order."""
    page = login_inventory(driver)
    names = page.get_product_names()
    page.sort_by("az")
    page.wait_for_sorted(sorted(names))
    page.sort_by("za")
    page.wait_for_sorted(sorted(names, reverse=True))
    assert page.get_product_names() == sorted(names, reverse=True)


@pytest.mark.inventory
def test_tc_prod_010_sort_products_price_low_to_high(driver):
    """TC-PROD-010: price sorting low to high lists the cheapest first."""
    page = login_inventory(driver)
    prices = page.get_product_prices()
    page.sort_by("lohi")
    page.wait_for_sorted_prices(sorted(prices))
    assert page.get_product_prices() == sorted(prices)


@pytest.mark.inventory
def test_tc_prod_011_sort_products_price_high_to_low(driver):
    """TC-PROD-011: price sorting high to low lists the most expensive first."""
    page = login_inventory(driver)
    prices = page.get_product_prices()
    page.sort_by("hilo")
    page.wait_for_sorted_prices(sorted(prices, reverse=True))
    assert page.get_product_prices() == sorted(prices, reverse=True)


@pytest.mark.inventory
@pytest.mark.ui
def test_tc_prod_012_product_images_displayed(driver):
    """TC-PROD-012: every product displays its own product image."""
    page = login_inventory(driver)
    sources = page.get_product_image_sources()
    alts = page.get_product_image_alts()
    assert len(sources) == 6
    # Six products should show six different image files.
    assert len(set(sources)) == 6
    assert all(src and src.startswith("http") for src in sources)
    assert all(alt for alt in alts)


@pytest.mark.inventory
@pytest.mark.ui
def test_tc_prod_013_add_button_becomes_remove(driver):
    """TC-PROD-013: the Add to cart button becomes Remove after adding."""
    page = login_inventory(driver)
    page.add_to_cart(ONESIE)
    assert page.get_button_text(ONESIE) == "Remove"


@pytest.mark.inventory
@pytest.mark.ui
def test_tc_prod_014_product_detail_page_opens(driver):
    """TC-PROD-014: clicking a product name opens its detail page."""
    page = login_inventory(driver)
    page.open_product("Sauce Labs Fleece Jacket")
    assert "inventory-item.html" in driver.current_url
    detail_name = driver.find_element(By.CLASS_NAME, "inventory_details_name").text
    assert "Sauce Labs Fleece Jacket" in detail_name
    # Going back with the browser returns to the product grid.
    driver.back()
    assert "inventory.html" in driver.current_url
    assert page.is_loaded()


@pytest.mark.inventory
@pytest.mark.ui
def test_tc_prod_015_sidebar_menu_opens(driver):
    """TC-PROD-015: the burger menu opens with the logout and reset links."""
    page = login_inventory(driver)
    page.open_menu()
    assert page.menu_logout_visible()
    assert page.is_visible(page.RESET_LINK)


@pytest.mark.inventory
@pytest.mark.defect_probe
def test_tc_prod_016_problem_user_product_images_are_unique(driver):
    """TC-PROD-016: problem_user should still show each product's own image."""
    # Defect probe: expected to fail because problem_user shows the same
    # image for every product.
    page = login_inventory(driver, PROBLEM_USER)
    sources = page.get_product_image_sources()
    assert len(set(sources)) == len(sources), (
        f"problem_user renders {len(set(sources))} distinct image(s) "
        f"for {len(sources)} products"
    )


@pytest.mark.inventory
@pytest.mark.defect_probe
def test_tc_prod_017_problem_user_can_remove_from_inventory(driver):
    """TC-PROD-017: the Remove button on the grid should clear the item."""
    # Defect probe: expected to fail because the Remove click has no effect
    # for problem_user. The test clicks directly (no retry helper) and polls
    # the badge for 3 seconds so the bug fails fast with a clear message.
    page = login_inventory(driver, PROBLEM_USER)
    page.add_to_cart(BACKPACK)
    remove_button = (By.XPATH, page._card_button_xpath(BACKPACK, "remove"))
    page.click(remove_button)
    try:
        WebDriverWait(driver, 3).until(
            lambda _: page.get_cart_badge_count() == 0
        )
    except TimeoutException:
        pass
    assert page.get_cart_badge_count() == 0, (
        "Remove button did not clear the cart for problem_user"
    )


@pytest.mark.inventory
@pytest.mark.defect_probe
def test_tc_prod_018_problem_user_sorting_works(driver):
    """TC-PROD-018: Z to A sorting should reorder problem_user's grid."""
    # Defect probe: expected to fail because the sort dropdown does not
    # reorder the product grid for problem_user.
    page = login_inventory(driver, PROBLEM_USER)
    expected = sorted(page.get_product_names(), reverse=True)
    page.sort_by("za")
    try:
        WebDriverWait(driver, 3).until(
            lambda _: page.get_product_names() == expected
        )
    except TimeoutException:
        pass
    assert page.get_product_names() == expected, (
        "Sorting Z to A did not reorder the grid for problem_user"
    )


@pytest.mark.inventory
@pytest.mark.defect_probe
def test_tc_prod_019_visual_user_prices_match_catalogue(driver):
    """TC-PROD-019: visual_user should show the catalogue price for every product."""
    # Defect probe: expected to fail because visual_user shows wrong,
    # randomly generated prices on every login.
    page = login_inventory(driver, VISUAL_USER)
    names = page.get_product_names()
    expected = [EXPECTED_PRODUCTS[name] for name in names]
    actual = page.get_product_prices()
    assert actual == expected, (
        f"visual_user shows prices {actual} instead of the catalogue prices {expected}"
    )


@pytest.mark.inventory
@pytest.mark.defect_probe
def test_tc_prod_020_visual_user_backpack_image_is_correct(driver):
    """TC-PROD-020: visual_user should show the real Backpack image."""
    # Defect probe: expected to fail because the Backpack card shows a
    # 404 placeholder image instead of the backpack photo.
    page = login_inventory(driver, VISUAL_USER)
    sources = dict(zip(page.get_product_names(), page.get_product_image_sources()))
    source = sources.get(BACKPACK) or ""
    assert "sauce-backpack" in source, (
        f"visual_user shows {source} for {BACKPACK}"
    )


@pytest.mark.inventory
@pytest.mark.defect_probe
def test_tc_prod_021_problem_user_product_detail_matches(driver):
    """TC-PROD-021: clicking Sauce Labs Backpack should open the Backpack detail page."""
    # Defect probe: expected to fail because every product name opens the
    # same detail page for problem_user.
    page = login_inventory(driver, PROBLEM_USER)
    page.open_product(BACKPACK)
    detail_name = driver.find_element(By.CLASS_NAME, "inventory_details_name").text
    assert BACKPACK in detail_name, (
        f"Clicking {BACKPACK} opened the {detail_name} detail page"
    )
