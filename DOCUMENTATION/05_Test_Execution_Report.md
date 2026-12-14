# Test Execution Report

**Project:** SauceDemo automated testing (IT-TESTQUA31 final project)

**Student:** ESTRERA, JOHN SABIAN B. - BSIT-3A

**Execution date:** 15 December 2026

**Report artifacts:** `TEST_REPORTS/test_report.html`, `TEST_REPORTS/test_results.xml`

## 1. Execution Environment

| Item | Value |
|---|---|
| Operating system | Windows 10 (build 10.0.26300) |
| Browser | Google Chrome 158.0.8127.108, headless mode |
| Driver | ChromeDriver 158.0.8127.107 |
| Python | 3.14.6 |
| Selenium | 4.52.0 |
| Pytest | 9.2.0 |
| pytest-html | 4.2.0 |
| Application | https://www.saucedemo.com/ |

## 2. Command Used

```
cd SOURCE_CODE
set HEADLESS=true
set CHROMEDRIVER=C:\Users\admin\OneDrive\Desktop\TESTQUAQUA\_drivers\chromedriver.exe
python -m pytest --html=reports/test_report.html --self-contained-html --junitxml=reports/test_results.xml -q
```

Total execution time: 414.46 seconds (6 minutes 54 seconds).

## 3. Overall Result

| Result | Count |
|---|---|
| Total test cases | 77 |
| Passed | 67 |
| Failed | 10 |
| Skipped | 0 |
| Pass rate | 87.01 percent |

Pass rate formula: passed / (total - skipped) = 67 / (77 - 0) = 87.01 percent.

The minimum requirement of 50 test cases is exceeded by 27 cases.

## 4. Result by Module

| Module | Test file | Total | Passed | Failed |
|---|---|---|---|---|
| Login and Authentication | test_login.py | 14 | 14 | 0 |
| Product Inventory | test_inventory.py | 21 | 15 | 6 |
| Shopping Cart | test_cart.py | 15 | 14 | 1 |
| Checkout Information | test_checkout.py | 13 | 10 | 3 |
| Checkout Overview and Order | test_order.py | 11 | 11 | 0 |
| Logout and Access Control | test_logout.py | 3 | 3 | 0 |
| Total | | 77 | 67 | 10 |

## 5. Failed Tests

All ten failures are deliberate defect probes against the SauceDemo anomaly
accounts. Each one asserts expected behavior, fails because the application
misbehaves, and keeps a screenshot as evidence.

| Test case | Test | Bug | Duration | Assertion message |
|---|---|---|---|---|
| TC-PROD-016 | test_tc_prod_016_problem_user_product_images_are_unique | BUG-001 | 4.51 s | problem_user renders 1 distinct image(s) for 6 products |
| TC-PROD-017 | test_tc_prod_017_problem_user_can_remove_from_inventory | BUG-002 | 7.89 s | Remove button did not clear the cart for problem_user |
| TC-PROD-018 | test_tc_prod_018_problem_user_sorting_works | BUG-003 | 8.57 s | Sorting Z to A did not reorder the grid for problem_user |
| TC-PROD-019 | test_tc_prod_019_visual_user_prices_match_catalogue | BUG-007 | 4.56 s | visual_user shows prices [94.66, 66.16, 38.81, 46.07, 90.86, 21.98] instead of the catalogue prices [29.99, 9.99, 15.99, 49.99, 7.99, 15.99] |
| TC-PROD-020 | test_tc_prod_020_visual_user_backpack_image_is_correct | BUG-008 | 4.78 s | visual_user shows https://www.saucedemo.com/assets/sl-404-Cq1a9k9X.jpg for Sauce Labs Backpack |
| TC-PROD-021 | test_tc_prod_021_problem_user_product_detail_matches | BUG-010 | 4.60 s | Clicking Sauce Labs Backpack opened the Sauce Labs Fleece Jacket detail page |
| TC-CART-015 | test_tc_cart_015_visual_user_checkout_button_position | BUG-009 | 4.83 s | Checkout button sits at y=0, Continue Shopping at y=392 |
| TC-CHK-011 | test_tc_chk_011_error_user_blank_last_name_should_not_advance | BUG-004 | 16.15 s | Continue advanced to the overview even though error_user left Last Name empty |
| TC-CHK-012 | test_tc_chk_012_error_user_last_name_accepts_input | BUG-005 | 9.77 s | error_user Last Name field shows '' after typing 'Estrera' |
| TC-CHK-013 | test_tc_chk_013_problem_user_checkout_keeps_typed_information | BUG-006 | 11.98 s | problem_user checkout form shows ['Estrera', '', '6000'] after typing the customer information |

Screenshots for each failure are stored in `SCREENSHOTS/` with readable names,
and the same images are embedded in the HTML report.

## 6. Notes on Other Accounts

- `performance_glitch_user` completed login within the 30 second allowance
  (observed around 6.6 seconds), so TC-LOGIN-013 passed.
- `locked_out_user` produced the expected lock-out message (TC-LOGIN-006).
- `problem_user` and `error_user` logged in normally; their defects appear in
  catalog, cart and checkout behavior, which is why TC-LOGIN-011 and TC-CART-014 pass.
- `visual_user` logged in and reached the inventory page (TC-LOGIN-014). Its visual
  defects are confirmed by TC-PROD-019 (wrong prices), TC-PROD-020 (placeholder
  Backpack image) and TC-CART-015 (misplaced Checkout button).
- Headless Chrome sometimes drops keyboard input on the re-rendered checkout
  fields. `BasePage.type` reads the field value back and, when the text did not
  stick, sets it through the input's own `input` event so the form still receives
  the value. The failure screenshots show the real application behavior.

## 7. How to Reproduce

1. Install the pinned dependencies with `pip install -r requirements.txt`.
2. Run the full suite or a single module:

```
pytest
pytest tests/test_inventory.py
pytest -m defect_probe
```

3. Open `reports/test_report.html` in a browser. The file is self-contained, so
   screenshots are visible without any extra files.
