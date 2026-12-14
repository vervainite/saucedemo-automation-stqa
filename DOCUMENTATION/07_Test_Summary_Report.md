# Test Summary Report

**Project:** SauceDemo automated testing (IT-TESTQUA31 final project)

**Student:** ESTRERA, JOHN SABIAN B. - BSIT-3A

**Date:** 15 December 2026

## 1. Purpose

This report summarizes the final automated test execution for the SauceDemo web
application and states what was verified, what failed, and what should happen next.

## 2. What Was Tested

Six modules of https://www.saucedemo.com/:

1. Login and Authentication: valid, invalid, empty and locked-out credentials, error messages.
2. Product Inventory: catalogue, names, prices, images, add and remove, four sort orders, detail page, sidebar menu, anomaly-account behavior.
3. Shopping Cart: contents, quantities, prices, remove, continue shopping, checkout entry, button layout.
4. Checkout Information: valid data, four required-field errors, dismissal, cancel, anomaly-account form behavior.
5. Checkout Overview and Order: order summary, subtotal, tax, total, payment and shipping, finish.
6. Logout and Access Control: logout, protected inventory URL after logout, sidebar link.

The suite mixes functional, negative, boundary, regression, UI and data validation
checks, as required by the course brief.

## 3. Final Numbers

| Metric | Value |
|---|---|
| Automated test cases | 77 |
| Passed | 67 |
| Failed | 10 |
| Skipped | 0 |
| Pass rate | 87.01 percent |
| Execution time | 6 minutes 54 seconds |
| Defects documented | 10 |

Every test case in the suite ran on a fresh Chrome session. No test depended on
another test's result.

## 4. Defects Found

| Bug | Module | Summary | Severity | Priority |
|---|---|---|---|---|
| BUG-001 | Inventory | problem_user sees the same image for all six products | Medium | Low |
| BUG-002 | Inventory | Remove on the grid does not remove the item for problem_user | High | Medium |
| BUG-003 | Inventory | Sorting does not reorder the grid for problem_user | Medium | Low |
| BUG-004 | Checkout | Continue advances to the overview with an empty Last Name for error_user | High | Medium |
| BUG-005 | Checkout | Last Name field rejects typed text for error_user | High | Medium |
| BUG-006 | Checkout | Checkout form drops or changes typed information for problem_user | High | Medium |
| BUG-007 | Inventory | visual_user product prices do not match the catalogue | High | Medium |
| BUG-008 | Inventory | visual_user Backpack card shows a placeholder dog image | Medium | Low |
| BUG-009 | Shopping Cart | Checkout button is misplaced over the header for visual_user | Medium | Low |
| BUG-010 | Inventory | Clicking Sauce Labs Backpack opens the Fleece Jacket detail page for problem_user | Medium | Medium |

All ten defects are reproducible with the published SauceDemo anomaly accounts.
The standard_user shopping flow passed every check, including totals: subtotal
39.98, tax 3.20, total 43.18. The ten failed tests are the deliberate defect
probes; the other 67 checks passed.

## 5. Quality Assessment

- The standard user journey (login, browse, cart, checkout, order, logout) works
  as expected in all 67 passing checks.
- The ten failures are genuine application behavior, not flaky automation. Each
  failure was reproduced on repeat runs and is backed by a screenshot.
- Synchronization uses explicit waits everywhere; no fixed sleeps are used in the
  test framework.
- The suite is repeatable: dependency versions are pinned and the ChromeDriver
  version matches the installed Chrome.

## 6. Recommendations

1. Fix BUG-002, BUG-004, BUG-005, BUG-006 and BUG-007 first, because they affect
   the cart or checkout flow for the affected accounts.
2. Add a regression run of the suite before any change to the checkout pages.
3. Fix the visual defects BUG-001, BUG-003, BUG-008, BUG-009 and BUG-010 in the
   next UI pass and add visual regression checks for visual_user.
4. Keep the HTML report as evidence for future regression cycles; compare pass
   counts run to run.

## 7. Conclusion

The project delivered a working Pytest and Selenium framework with the Page
Object Model, 77 automated test cases, an HTML report with embedded screenshots,
a JUnit XML result file, and ten documented defects with evidence. The suite
meets and exceeds the 50-case course requirement and provides a repeatable
regression baseline for the application.
