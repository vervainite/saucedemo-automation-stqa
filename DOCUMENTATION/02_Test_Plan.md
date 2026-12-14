# Test Plan

**Project:** SauceDemo automated testing framework (IT-TESTQUA31 final project)

**Prepared by:** ESTRERA, JOHN SABIAN B.

**Date:** 13 December 2026

## 1. Objectives

1. Verify that the six SauceDemo modules work as described in the requirements.
2. Prove that the Page Object Model, Pytest fixtures, parametrization and explicit waits
   work together in one framework.
3. Produce real execution evidence: HTML report, JUnit XML and screenshots.
4. Find, document and explain defects, including the intentional behaviour of the special
   accounts.

## 2. Scope

### 2.1 In scope

- Login and authentication, including negative and locked out cases.
- Product listing, sorting, product detail and add/remove on the inventory page.
- Cart contents, quantities, removal, continue shopping and checkout navigation.
- Checkout information validation and cancel.
- Checkout overview totals, tax, payment and shipping information, finish and cancel.
- Order confirmation, back home, logout and access control after logout.
- UI checks on titles, buttons, images and error banners.
- Functional, positive, negative, boundary, UI, data validation and regression testing.

### 2.2 Out of scope

- Real payments, shipping, database or API testing.
- Load, stress and security testing.
- Mobile and tablet layouts.
- Firefox execution is supported by the configuration but was not executed because
  Firefox is not installed in the test environment.

## 3. Test Approach

| Test type | How it is applied | Modules |
|---|---|---|
| Functional | Walk each feature through its normal path and assert the visible result | All |
| Positive | Valid login, valid customer information, complete purchase | Login, checkout, order |
| Negative | Invalid credentials, empty fields, protected URL after logout | Login, checkout, logout |
| Boundary value | Empty strings for first name, last name, postal code and password | Login, checkout |
| Data validation | Catalogue names and prices, subtotal, 8 percent tax, total, per-line quantity | Inventory, cart, overview |
| UI testing | Logo, fields, buttons, images, sidebar menu, page titles | All except cart totals |
| Regression | The whole suite can be rerun after any change; reports are compared | All |
| Exception handling | Waits catch timeouts; a dropped click is retried until the expected effect appears | All |
| Parallel execution | pytest-xdist with `-n 4`; screenshot names include a timestamp and random suffix | All |
| Cross-browser | `BROWSER=firefox` switches the driver factory; not executed in this environment | All |

## 4. Test Environment

| Item | Value |
|---|---|
| Application under test | https://www.saucedemo.com/ |
| Operating system | Windows 10 (build 10.0.26300), 64-bit |
| Browser | Google Chrome 158.0.8127.108 |
| Browser driver | ChromeDriver 158.0.8127.107 |
| Python | 3.14.6 |
| Pytest | 9.2.0 |
| Selenium | 4.52.0 |
| pytest-html | 4.2.0 |
| pytest-xdist | 3.9.0 |
| pytest-rerunfailures | 16.7 |
| Execution mode | Headless Chrome, window 1920 x 1080 |
| Editor | Visual Studio Code |
| Version control | Git and GitHub: https://github.com/vervainite/saucedemo-automation-stqa |

## 5. Test Data

### 5.1 Accounts

| Username | Password | Use |
|---|---|---|
| standard_user | secret_sauce | Main positive path |
| locked_out_user | secret_sauce | Login rejection (TC-LOGIN-006) |
| problem_user | secret_sauce | Anomaly probes (TC-PROD-016 to 018, TC-PROD-021, TC-CHK-013) |
| performance_glitch_user | secret_sauce | Slow login (TC-LOGIN-013) |
| error_user | secret_sauce | Anomaly probes (TC-CART-014, TC-CHK-011, TC-CHK-012) |
| visual_user | secret_sauce | Anomaly probes (TC-LOGIN-014, TC-PROD-019, TC-PROD-020, TC-CART-015) |

### 5.2 Customer information

| Field | Value |
|---|---|
| First name | Sabian |
| Last name | Estrera |
| Postal code | 6000 |

Additional data sets: empty first name, empty last name, empty postal code, all fields
empty, and first name with a space ("Sabian John").

### 5.3 Catalogue

| Product | Price |
|---|---|
| Sauce Labs Backpack | 29.99 |
| Sauce Labs Bike Light | 9.99 |
| Sauce Labs Bolt T-Shirt | 15.99 |
| Sauce Labs Fleece Jacket | 49.99 |
| Sauce Labs Onesie | 7.99 |
| Test.allTheThings() T-Shirt (Red) | 15.99 |

Two-product totals used in the overview tests: Backpack (29.99) + Bike Light (9.99) =
39.98 item total, 3.20 tax, 43.18 total.

## 6. Schedule

| Phase | Activity | Output | Status |
|---|---|---|---|
| 1 | Read the guidelines, explore SauceDemo, list scenarios | Requirement list, scenario list | Completed |
| 2 | Write test cases and expected results | 77 documented test cases | Completed |
| 3 | Build the framework: config, page objects, fixtures | Runnable POM framework | Completed |
| 4 | Implement the automated tests and defect probes | 77 automated tests | Completed |
| 5 | Execute the suite and investigate failures | HTML report, XML, screenshots | Completed |
| 6 | Write the defect, execution and summary reports | Reports | Completed |
| 7 | Prepare the presentation and package the submission | PPTX, ZIP | Completed |

All phases were done in the week before the 13 December 2026 deadline.

## 7. Entry and Exit Criteria

### 7.1 Entry criteria

1. Requirements and test data are defined.
2. Python packages in `requirements.txt` are installed.
3. Chrome and a matching ChromeDriver are available.
4. SauceDemo is reachable from the test machine.

### 7.2 Exit criteria

1. All 77 test cases have been executed.
2. Every failure has been analysed and classified as a defect or as intentional
   account behaviour.
3. The HTML report and JUnit XML are generated from the final run.
4. Failure screenshots exist for every failed test.
5. All documentation deliverables are complete.

## 8. Suspension and Resumption

Testing is suspended if SauceDemo is unreachable or ChromeDriver cannot start Chrome.
Testing resumes when the site is available again; the suite is simply rerun because every
test starts from a fresh browser session.

## 9. Risks

| Risk | Impact | Mitigation |
|---|---|---|
| SauceDemo is offline | Whole suite cannot run | Re-run later; tests are isolated per browser session |
| Chrome and ChromeDriver version mismatch | Driver will not start | Use the matching driver and `CHROMEDRIVER` variable |
| Headless Chrome drops a synthetic click on the fixed header | A test would fail wrongly | Header and menu links use the element's own click handler; other actions retry until the expected result appears |
| Special accounts behave intentionally badly | Failed tests on `problem_user`, `error_user` and `visual_user` | Failures are analysed and documented as observed behaviour |
| Headless Chrome drops keyboard input on checkout fields | Checkout tests would fail wrongly | `BasePage.type` reads the value back and falls back to the field's input event |
| Internet latency | Slow tests, occasional timeout | Explicit waits of 10 seconds and 30 seconds for the slow account |
| Parallel runs overwrite screenshots | Lost evidence | Screenshot names include a timestamp and a random suffix |

## 10. Deliverables

| Deliverable | Location |
|---|---|
| Source code | `SOURCE_CODE/` |
| Documentation set | `DOCUMENTATION/` |
| Test cases | `TEST_CASES/` |
| Reports (HTML, XML, execution table) | `TEST_REPORTS/` |
| Screenshots | `SCREENSHOTS/` |
| Bug reports | `BUG_REPORTS/` |
| Presentation | `PRESENTATION/` |
| README | root and `SOURCE_CODE/README.md` |

## 11. Roles

This is an individual project. The student acts as test planner, automation engineer,
executor, defect analyst and reporter. The instructor reviews the deliverables.
