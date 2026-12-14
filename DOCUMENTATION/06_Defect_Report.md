# Defect Report

**Project:** SauceDemo automated testing (IT-TESTQUA31 final project)

**Student:** ESTRERA, JOHN SABIAN B. - BSIT-3A

**Execution date:** 14 December 2026

**Application under test:** https://www.saucedemo.com/ (Chrome 158, headless, Windows 10)

## 1. Summary

Four defects were confirmed by the automated defect-probe tests. All four occur only
with the dedicated SauceDemo anomaly accounts (`problem_user` and `error_user`); the
standard shopping flow behaves as expected.

| Bug ID | Module | Title | Severity | Priority | Status |
|---|---|---|---|---|---|
| BUG-001 | Inventory | problem_user sees the same product image for all six products | Medium | Low | Open |
| BUG-002 | Inventory | Remove on the grid does not remove the product for problem_user | High | Medium | Open |
| BUG-003 | Inventory | Product sorting does not reorder the grid for problem_user | Medium | Low | Open |
| BUG-004 | Checkout | Continue does not advance to the overview for error_user | High | Medium | Open |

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

### BUG-004 - Continue does not advance for error_user

| Field | Description |
|---|---|
| Bug ID | BUG-004 |
| Module | Checkout Information |
| Bug Title | Continue button does not advance to the overview for error_user |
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

The browser navigates to checkout-step-two.html (the checkout overview page).

**Actual result**

The form stays on checkout-step-one.html. No validation message explains why the
page did not advance.

**Evidence**

- Failed test: `tests/test_checkout.py::test_tc_chk_011_error_user_can_continue_checkout`
- Screenshot: `SCREENSHOTS/TC-CHK-011_error_user_continue.png`
- Execution log: `TEST_REPORTS/test_results.xml`, `TEST_REPORTS/test_report.html`

![BUG-004: error_user still on Checkout: Your Information after clicking Continue, cart badge 1](../SCREENSHOTS/TC-CHK-011_error_user_continue.png)

## 3. Note on Intentional Demo Behavior

SauceDemo publishes `problem_user` and `error_user` as deliberately broken accounts
for testing practice. The four defects above are consistent with that design. They are
reported here because the project rubric requires defect documentation, and they
demonstrate that the automated checks detect real anomalies instead of passing blindly.

The standard_user flow was verified defect-free for all functional modules: login,
inventory, cart, checkout information, overview totals and order completion.
