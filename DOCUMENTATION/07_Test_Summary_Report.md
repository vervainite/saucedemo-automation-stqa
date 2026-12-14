# Test Summary Report

**Project:** SauceDemo automated testing (IT-TESTQUA31 final project)

**Student:** ESTRERA, JOHN SABIAN B. - BSIT-3A

**Date:** 14 December 2026

## 1. Purpose

This report summarizes the final automated test execution for the SauceDemo web
application and states what was verified, what failed, and what should happen next.

## 2. What Was Tested

Six modules of https://www.saucedemo.com/:

1. Login and Authentication: valid, invalid, empty and locked-out credentials, error messages.
2. Product Inventory: catalogue, names, prices, images, add and remove, four sort orders, detail page, sidebar menu.
3. Shopping Cart: contents, quantities, prices, remove, continue shopping, checkout entry.
4. Checkout Information: valid data, four required-field errors, dismissal, cancel.
5. Checkout Overview and Order: order summary, subtotal, tax, total, payment and shipping, finish.
6. Logout and Access Control: logout, protected inventory URL after logout, sidebar link.

The suite mixes functional, negative, boundary, regression, UI and data validation
checks, as required by the course brief.

## 3. Final Numbers

| Metric | Value |
|---|---|
| Automated test cases | 71 |
| Passed | 67 |
| Failed | 4 |
| Skipped | 0 |
| Pass rate | 94.37 percent |
| Execution time | 6 minutes 24 seconds |
| Defects documented | 4 |

Every test case in the suite ran on a fresh Chrome session. No test depended on
another test's result.

## 4. Defects Found

| Bug | Module | Summary | Severity | Priority |
|---|---|---|---|---|
| BUG-001 | Inventory | problem_user sees the same image for all six products | Medium | Low |
| BUG-002 | Inventory | Remove on the grid does not remove the item for problem_user | High | Medium |
| BUG-003 | Inventory | Sorting does not reorder the grid for problem_user | Medium | Low |
| BUG-004 | Checkout | Continue does not advance to the overview for error_user | High | Medium |

All four defects are reproducible with the published SauceDemo anomaly accounts.
The standard_user shopping flow passed every check, including totals: subtotal
39.98, tax 3.20, total 43.18.

## 5. Quality Assessment

- The standard user journey (login, browse, cart, checkout, order, logout) works
  as expected in all 67 passing checks.
- The four failures are genuine application behavior, not flaky automation. Each
  failure was reproduced on repeat runs and is backed by a screenshot.
- Synchronization uses explicit waits everywhere; no fixed sleeps are used in the
  test framework.
- The suite is repeatable: dependency versions are pinned and the ChromeDriver
  version matches the installed Chrome.

## 6. Recommendations

1. Fix BUG-002 and BUG-004 first, because both block a complete purchase for the
   affected accounts.
2. Add a regression run of the suite before any change to the checkout pages.
3. Extend the suite with order history checks and with visual regression checks for
   visual_user if visual testing becomes part of scope.
4. Keep the HTML report as evidence for future regression cycles; compare pass
   counts run to run.

## 7. Conclusion

The project delivered a working Pytest and Selenium framework with the Page
Object Model, 71 automated test cases, an HTML report with embedded screenshots,
a JUnit XML result file, and four documented defects with evidence. The suite
meets and exceeds the 50-case course requirement and provides a repeatable
regression baseline for the application.
