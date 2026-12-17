# Defect Report

**Project:** SauceDemo automated testing (IT-TESTQUA31 final project)

**Student:** ESTRERA, JOHN SABIAN B. - BSIT-3A

**Execution date:** 15 December 2026

**Application under test:** https://www.saucedemo.com/ (Chrome 158, headless, Windows 10)

## 1. Summary

Ten defects were confirmed by the automated defect-probe tests. All ten occur only
with the dedicated SauceDemo anomaly accounts (`problem_user`, `error_user` and
`visual_user`); the standard shopping flow behaves as expected.

| Bug ID | Module | Title | Severity | Priority | Status |
|---|---|---|---|---|---|
| BUG-001 | Inventory | problem_user sees the same product image for all six products | Medium | Low | Open |
| BUG-002 | Inventory | Remove on the grid does not remove the product for problem_user | High | Medium | Open |
| BUG-003 | Inventory | Product sorting does not reorder the grid for problem_user | Medium | Low | Open |
| BUG-004 | Checkout | Continue advances to the overview with an empty Last Name for error_user | High | Medium | Open |
| BUG-005 | Checkout | Last Name field rejects typed text for error_user and Continue still advances | High | Medium | Open |
| BUG-006 | Checkout | Checkout form drops or changes typed customer information for problem_user | High | Medium | Open |
| BUG-007 | Inventory | visual_user product prices do not match the catalogue | High | Medium | Open |
| BUG-008 | Inventory | visual_user Backpack card shows a placeholder dog image | Medium | Low | Open |
| BUG-009 | Shopping Cart | Checkout button is misplaced over the header for visual_user | Medium | Low | Open |
| BUG-010 | Inventory | Clicking Sauce Labs Backpack opens the Fleece Jacket detail page for problem_user | Medium | Medium | Open |

## 2. Bug Details

### BUG-001 - Duplicate product images for problem_user

| Field | Description |
|---|---|
| Bug ID | BUG-001 |
| Module | Inventory |
| Bug Title | problem_user sees the same product image for all six products |
| Severity | Medium |
| Priority | Low |
| Test Case | TC-PROD-016 |
| Account | problem_user / secret_sauce |

**Steps to reproduce**

1. Open https://www.saucedemo.com/.
2. Log in as problem_user with password secret_sauce.
3. Observe the product grid on the inventory page.

**Expected result**

Each of the six products displays its own image, so the page contains six distinct
image sources.

**Actual result**

All six product cards show the same image. Reading the `src` attribute of every
product image returns only 1 unique value across 6 products.

**Evidence**

- Failed test: `tests/test_inventory.py::test_tc_prod_016_problem_user_product_images_are_unique`
- Screenshot: `SCREENSHOTS/TC-PROD-016_problem_user_images.png`
- Execution log: `TEST_REPORTS/test_results.xml`, `TEST_REPORTS/test_report.html`

![BUG-001: problem_user inventory with the same image on all six product cards](../SCREENSHOTS/TC-PROD-016_problem_user_images.png)

### BUG-002 - Remove button is a no-op for problem_user

| Field | Description |
|---|---|
| Bug ID | BUG-002 |
| Module | Inventory / Shopping Cart |
| Bug Title | Remove button on the inventory grid does not remove the product for problem_user |
| Severity | High |
| Priority | Medium |
| Test Case | TC-PROD-017 |
| Account | problem_user / secret_sauce |

**Steps to reproduce**

1. Log in as problem_user.
2. Click "Add to cart" on Sauce Labs Backpack. The cart badge shows 1.
3. Click the "Remove" button on the same product card.

**Expected result**

The button returns to "Add to cart" and the cart badge disappears (cart count 0).

**Actual result**

The cart badge stays at 1, so the item cannot be removed from the inventory grid.

**Evidence**

- Failed test: `tests/test_inventory.py::test_tc_prod_017_problem_user_can_remove_from_inventory`
- Screenshot: `SCREENSHOTS/TC-PROD-017_problem_user_remove.png`
- Execution log: `TEST_REPORTS/test_results.xml`, `TEST_REPORTS/test_report.html`

![BUG-002: problem_user inventory after Remove, the cart badge stays at 1 and the button still says Remove](../SCREENSHOTS/TC-PROD-017_problem_user_remove.png)

### BUG-003 - Sorting is a no-op for problem_user

| Field | Description |
|---|---|
| Bug ID | BUG-003 |
| Module | Inventory |
| Bug Title | Product sorting does not reorder the grid for problem_user |
| Severity | Medium |
| Priority | Low |
| Test Case | TC-PROD-018 |
| Account | problem_user / secret_sauce |

**Steps to reproduce**

1. Log in as problem_user.
2. In the sort dropdown select "Name (Z to A)".

**Expected result**

The product grid reorders so the names are in descending alphabetical order.

**Actual result**

The grid stays in ascending order. The check waits 3 seconds for the descending
order and times out.

**Evidence**

- Failed test: `tests/test_inventory.py::test_tc_prod_018_problem_user_sorting_works`
- Screenshot: `SCREENSHOTS/TC-PROD-018_problem_user_sorting.png`
- Execution log: `TEST_REPORTS/test_results.xml`, `TEST_REPORTS/test_report.html`

![BUG-003: problem_user with Name (Z to A) selected, the grid still shows names in ascending order](../SCREENSHOTS/TC-PROD-018_problem_user_sorting.png)

### BUG-004 - Continue advances with an empty Last Name for error_user

| Field | Description |
|---|---|
| Bug ID | BUG-004 |
| Module | Checkout Information |
| Bug Title | Continue advances to the overview with an empty Last Name for error_user |
| Severity | High |
| Priority | Medium |
| Test Case | TC-CHK-011 |
| Account | error_user / secret_sauce |

**Steps to reproduce**

1. Log in as error_user.
2. Add Sauce Labs Backpack to the cart, open the cart and click Checkout.
3. Enter Sabian / Estrera / 6000 on the checkout information form.
4. Click Continue.

**Expected result**

Because the Last Name field is empty, the form should stay on checkout-step-one.html
and show "Error: Last Name is required".

**Actual result**

The Last Name field stays empty after typing, yet Continue opens checkout-step-two.html
("Checkout: Overview") without any validation message. The automated check fails with
"Continue advanced to the overview even though error_user left Last Name empty".

**Evidence**

- Failed test: `tests/test_checkout.py::test_tc_chk_011_error_user_blank_last_name_should_not_advance`
- Screenshot: `SCREENSHOTS/TC-CHK-011_error_user_continue.png`
- Execution log: `TEST_REPORTS/test_results.xml`, `TEST_REPORTS/test_report.html`

![BUG-004: error_user reached Checkout: Overview after clicking Continue with an empty Last Name](../SCREENSHOTS/TC-CHK-011_error_user_continue.png)

### BUG-005 - Last Name field rejects typed text for error_user

| Field | Description |
|---|---|
| Bug ID | BUG-005 |
| Module | Checkout Information |
| Bug Title | Last Name field rejects typed text for error_user and Continue still advances |
| Severity | High |
| Priority | Medium |
| Test Case | TC-CHK-012 |
| Account | error_user / secret_sauce |

**Steps to reproduce**

1. Log in as error_user.
2. Add Sauce Labs Backpack to the cart, open the cart and click Checkout.
3. Type Sabian into First Name, Estrera into Last Name and 6000 into Postal Code.
4. Observe the Last Name field, then click Continue.

**Expected result**

The Last Name field shows "Estrera" and, once all three fields are filled, Continue
opens the checkout overview.

**Actual result**

First Name and Postal Code accept text, but the Last Name field stays empty even after
typing. The automated check fills all three fields and reads the Last Name value, which
is "" (assertion message: "error_user Last Name field shows '' after typing 'Estrera'");
the form shows ['Sabian', '', '6000']. Continue still advances to checkout-step-two.html
even though Last Name is blank.

**Evidence**

- Failed test: `tests/test_checkout.py::test_tc_chk_012_error_user_last_name_accepts_input`
- Screenshot: `SCREENSHOTS/TC-CHK-012_error_user_last_name.png`
- Execution log: `TEST_REPORTS/test_results.xml`, `TEST_REPORTS/test_report.html`

![BUG-005: error_user checkout form with the Last Name field still empty after typing Estrera](../SCREENSHOTS/TC-CHK-012_error_user_last_name.png)

### BUG-006 - Checkout form corrupts typed information for problem_user

| Field | Description |
|---|---|
| Bug ID | BUG-006 |
| Module | Checkout Information |
| Bug Title | Checkout form drops or changes typed customer information for problem_user |
| Severity | High |
| Priority | Medium |
| Test Case | TC-CHK-013 |
| Account | problem_user / secret_sauce |

**Steps to reproduce**

1. Log in as problem_user.
2. Add Sauce Labs Backpack to the cart, open the cart and click Checkout.
3. Type Sabian into First Name, Estrera into Last Name and 6000 into Postal Code.
4. Click Continue.

**Expected result**

The form keeps "Sabian" in First Name, "Estrera" in Last Name and "6000" in Postal
Code, and Continue opens the checkout overview.

**Actual result**

The typed text does not stick. After typing "Sabian", "Estrera" and "6000", the form
shows ['Estrera', '', '6000'] for First Name, Last Name and Postal Code: First Name
receives the last name, Last Name stays empty and Postal Code accepts 6000. Continue
stays on checkout-step-one.html with the banner "Error: Last Name is required". The
automated check fails with "problem_user checkout form shows ['Estrera', '', '6000']
after typing the customer information".

**Evidence**

- Failed test: `tests/test_checkout.py::test_tc_chk_013_problem_user_checkout_keeps_typed_information`
- Screenshot: `SCREENSHOTS/TC-CHK-013_problem_user_checkout_fields.png`
- Execution log: `TEST_REPORTS/test_results.xml`, `TEST_REPORTS/test_report.html`

![BUG-006: problem_user checkout form showing Estrera in First Name, Last Name empty and 6000 in Postal Code](../SCREENSHOTS/TC-CHK-013_problem_user_checkout_fields.png)

### BUG-007 - visual_user product prices do not match the catalogue

| Field | Description |
|---|---|
| Bug ID | BUG-007 |
| Module | Inventory |
| Bug Title | visual_user product prices do not match the catalogue |
| Severity | High |
| Priority | Medium |
| Test Case | TC-PROD-019 |
| Account | visual_user / secret_sauce |

**Steps to reproduce**

1. Log in as visual_user.
2. Read the price shown on each of the six product cards.
3. Compare the prices with the catalogue (29.99, 9.99, 15.99, 49.99, 7.99, 15.99).

**Expected result**

Each product card shows its catalogue price: 29.99, 9.99, 15.99, 49.99, 7.99 and
15.99.

**Actual result**

The inventory page shows different random prices on every login. In the official run
the six cards showed $94.66, $66.16, $38.81, $46.07, $90.86 and $21.98 instead of
$29.99, $9.99, $15.99, $49.99, $7.99 and $15.99 (assertion message: "visual_user shows
prices [94.66, 66.16, 38.81, 46.07, 90.86, 21.98] instead of the catalogue prices
[29.99, 9.99, 15.99, 49.99, 7.99, 15.99]"). The cart page still shows the correct $29.99
for the Backpack, so only the inventory grid is wrong.

**Evidence**

- Failed test: `tests/test_inventory.py::test_tc_prod_019_visual_user_prices_match_catalogue`
- Screenshot: `SCREENSHOTS/TC-PROD-019_visual_user_prices.png`
- Execution log: `TEST_REPORTS/test_results.xml`, `TEST_REPORTS/test_report.html`

![BUG-007: visual_user inventory showing prices 94.66, 66.16, 38.81, 46.07, 90.86 and 21.98 instead of the catalogue prices](../SCREENSHOTS/TC-PROD-019_visual_user_prices.png)

### BUG-008 - visual_user Backpack card shows a placeholder dog image

| Field | Description |
|---|---|
| Bug ID | BUG-008 |
| Module | Inventory |
| Bug Title | visual_user Backpack card shows a placeholder dog image instead of the product image |
| Severity | Medium |
| Priority | Low |
| Test Case | TC-PROD-020 |
| Account | visual_user / secret_sauce |

**Steps to reproduce**

1. Log in as visual_user.
2. Look at the image on the Sauce Labs Backpack card.
3. Read the `src` attribute of that image.

**Expected result**

The Backpack card shows the Backpack image with a source containing "sauce-backpack".

**Actual result**

The Backpack card shows a photo of a pug dog. Its `src` is
`https://www.saucedemo.com/assets/sl-404-Cq1a9k9X.jpg`, a 404 placeholder, so the
check fails with "visual_user shows https://www.saucedemo.com/assets/sl-404-Cq1a9k9X.jpg
for Sauce Labs Backpack". The other product images are correct.

**Evidence**

- Failed test: `tests/test_inventory.py::test_tc_prod_020_visual_user_backpack_image_is_correct`
- Screenshot: `SCREENSHOTS/TC-PROD-020_visual_user_backpack_image.png`
- Execution log: `TEST_REPORTS/test_results.xml`, `TEST_REPORTS/test_report.html`

![BUG-008: visual_user inventory with a pug placeholder image on the Sauce Labs Backpack card](../SCREENSHOTS/TC-PROD-020_visual_user_backpack_image.png)

### BUG-009 - Checkout button is misplaced on the cart page for visual_user

| Field | Description |
|---|---|
| Bug ID | BUG-009 |
| Module | Shopping Cart |
| Bug Title | Checkout button is misplaced over the header on the cart page for visual_user |
| Severity | Medium |
| Priority | Low |
| Test Case | TC-CART-015 |
| Account | visual_user / secret_sauce |

**Steps to reproduce**

1. Log in as visual_user.
2. Add Sauce Labs Backpack to the cart and open the cart page.
3. Observe the position of the Checkout button and compare it with Continue Shopping.

**Expected result**

Checkout and Continue Shopping sit on the same footer row, as they do for
standard_user.

**Actual result**

The green Checkout button is pinned to the top-right corner at y=0, overlapping the
header next to the cart icon, while Continue Shopping sits at y=392. The automated
check fails with "Checkout button sits at y=0, Continue Shopping at y=392".

**Evidence**

- Failed test: `tests/test_cart.py::test_tc_cart_015_visual_user_checkout_button_position`
- Screenshot: `SCREENSHOTS/TC-CART-015_visual_user_checkout_button.png`
- Execution log: `TEST_REPORTS/test_results.xml`, `TEST_REPORTS/test_report.html`

![BUG-009: visual_user cart page with the Checkout button overlapping the header at the top right](../SCREENSHOTS/TC-CART-015_visual_user_checkout_button.png)

### BUG-010 - Clicking Backpack opens the Fleece Jacket detail page for problem_user

| Field | Description |
|---|---|
| Bug ID | BUG-010 |
| Module | Inventory |
| Bug Title | Clicking Sauce Labs Backpack opens the Fleece Jacket detail page for problem_user |
| Severity | Medium |
| Priority | Medium |
| Test Case | TC-PROD-021 |
| Account | problem_user / secret_sauce |

**Steps to reproduce**

1. Log in as problem_user.
2. Click the name or image of Sauce Labs Backpack on the inventory grid.
3. Read the product name shown on the detail page.

**Expected result**

The detail page shows Sauce Labs Backpack (inventory-item.html?id=4), as it does for
standard_user.

**Actual result**

The browser opens inventory-item.html?id=5 and the page shows "Sauce Labs Fleece
Jacket" with price $49.99. The automated check fails with "Clicking Sauce Labs
Backpack opened the Sauce Labs Fleece Jacket detail page".

**Evidence**

- Failed test: `tests/test_inventory.py::test_tc_prod_021_problem_user_product_detail_matches`
- Screenshot: `SCREENSHOTS/TC-PROD-021_problem_user_detail.png`
- Execution log: `TEST_REPORTS/test_results.xml`, `TEST_REPORTS/test_report.html`

![BUG-010: problem_user detail page showing Sauce Labs Fleece Jacket after clicking Sauce Labs Backpack](../SCREENSHOTS/TC-PROD-021_problem_user_detail.png)

## 3. Note on Intentional Demo Behavior

SauceDemo publishes `problem_user`, `error_user` and `visual_user` as deliberately
broken accounts for testing practice. The ten defects above are consistent with that
design. They are reported here because the project rubric requires defect
documentation, and they demonstrate that the automated checks detect real anomalies
instead of passing blindly.

The standard_user flow was verified defect-free for all functional modules: login,
inventory, cart, checkout information, overview totals and order completion.
