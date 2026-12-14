# Test Execution Report

**Project:** SauceDemo automated testing (IT-TESTQUA31 final project)

**Student:** ESTRERA, JOHN SABIAN B. - BSIT-3A

**Execution date:** 14 December 2026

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
python -m pytest --html=reports/test_report.html --self-contained-html --junitxml=reports/test_results.xml -q
```

Total execution time: 340.19 seconds (5 minutes 40 seconds).

## 3. Overall Result

| Result | Count |
|---|---|
| Total test cases | 71 |
| Passed | 67 |
| Failed | 4 |
| Skipped | 0 |
| Pass rate | 94.37 percent |

Pass rate formula: passed / (total - skipped) = 67 / (71 - 0) = 94.37 percent.

The minimum requirement of 50 test cases is exceeded by 21 cases.

## 4. Result by Module

| Module | Test file | Total | Passed | Failed |
|---|---|---|---|---|
| Login and Authentication | test_login.py | 14 | 14 | 0 |
| Product Inventory | test_inventory.py | 18 | 15 | 3 |
| Shopping Cart | test_cart.py | 14 | 14 | 0 |
| Checkout Information | test_checkout.py | 11 | 10 | 1 |
| Checkout Overview and Order | test_order.py | 11 | 11 | 0 |
| Logout and Access Control | test_logout.py | 3 | 3 | 0 |
| Total | | 71 | 67 | 4 |

## 5. Failed Tests

All four failures are deliberate defect probes against the SauceDemo anomaly
accounts. Each one asserts expected behavior, fails because the application
misbehaves, and keeps a screenshot as evidence.

| Test case | Test | Duration | Assertion message |
|---|---|---|---|
| TC-PROD-016 | test_tc_prod_016_problem_user_product_images_are_unique | 4.01 s | problem_user renders 1 distinct image(s) for 6 products |
| TC-PROD-017 | test_tc_prod_017_problem_user_can_remove_from_inventory | 8.30 s | Remove button did not clear the cart for problem_user |
| TC-PROD-018 | test_tc_prod_018_problem_user_sorting_works | 7.58 s | Sorting Z to A did not reorder the grid for problem_user |
| TC-CHK-011 | test_tc_chk_011_error_user_can_continue_checkout | 7.76 s | Continue did not open the overview for error_user |

Screenshots for each failure are stored in `SCREENSHOTS/` with readable names,
and the same images are embedded in the HTML report.

## 6. Notes on Other Accounts

- `performance_glitch_user` completed login within the 30 second allowance
  (observed around 6.6 seconds), so TC-LOGIN-013 passed.
- `locked_out_user` produced the expected lock-out message (TC-LOGIN-006).
- `problem_user` and `error_user` logged in normally; their defects appear only
  in catalog and checkout behavior, which is why TC-LOGIN-011 and TC-CART-014 pass.
- `visual_user` logged in and reached the inventory page (TC-LOGIN-014). Its visual
  quirks do not change the functional checks, which is why the test passes.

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
