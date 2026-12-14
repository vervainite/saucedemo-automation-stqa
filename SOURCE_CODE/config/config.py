"""Shared settings for the whole test project.

Everything a test or a page object may need to know about the application
under test lives here: page addresses, browser options, user accounts,
checkout details, the tax rate and the expected product prices. Change a
value once in this file and every test picks it up.
"""

import os

# Page addresses on the SauceDemo site.
BASE_URL = "https://www.saucedemo.com/"
INVENTORY_URL = BASE_URL + "inventory.html"
CART_URL = BASE_URL + "cart.html"
CHECKOUT_INFO_URL = BASE_URL + "checkout-step-one.html"
CHECKOUT_OVERVIEW_URL = BASE_URL + "checkout-step-two.html"
CHECKOUT_COMPLETE_URL = BASE_URL + "checkout-complete.html"

# Browser settings. Each value can be overridden with an environment
# variable, for example: set HEADLESS=true before running pytest.
BROWSER = os.getenv("BROWSER", "chrome").strip().lower()
HEADLESS = os.getenv("HEADLESS", "false").strip().lower() == "true"
DEFAULT_TIMEOUT = int(os.getenv("DEFAULT_TIMEOUT", "10"))
WINDOW_WIDTH = 1920
WINDOW_HEIGHT = 1080

# SauceDemo accounts. All of them share the same password.
PASSWORD = "secret_sauce"
STANDARD_USER = "standard_user"
LOCKED_OUT_USER = "locked_out_user"
PROBLEM_USER = "problem_user"
PERFORMANCE_GLITCH_USER = "performance_glitch_user"
ERROR_USER = "error_user"
VISUAL_USER = "visual_user"

# Customer information typed into the checkout form.
CUSTOMER_FIRST_NAME = "Sabian"
CUSTOMER_LAST_NAME = "Estrera"
CUSTOMER_POSTAL_CODE = "6000"

# SauceDemo charges 8 percent tax on the item total.
TAX_RATE = 0.08

# Catalogue used by the data tests: product name -> price in dollars.
EXPECTED_PRODUCTS = {
    "Sauce Labs Backpack": 29.99,
    "Sauce Labs Bike Light": 9.99,
    "Sauce Labs Bolt T-Shirt": 15.99,
    "Sauce Labs Fleece Jacket": 49.99,
    "Sauce Labs Onesie": 7.99,
    "Test.allTheThings() T-Shirt (Red)": 15.99,
}
