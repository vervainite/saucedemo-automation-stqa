# Design and Implementation of an Automated Software Testing Framework Using Python, Pytest, and Selenium WebDriver: A Case Study of the SauceDemo E-Commerce Application

**Student:** ESTRERA, JOHN SABIAN B. - BSIT-3A

**Course:** IT-TESTQUA31 Testing & Quality Assurance

**Instructor:** Mr. Joie Velasco

**Date submitted:** 15 December 2026

**GitHub repository:** https://github.com/vervainite/saucedemo-automation-stqa

## What this project is

An automated test suite for the SauceDemo (Swag Labs) e-commerce demo site at
https://www.saucedemo.com/. The suite is written in Python with Pytest and Selenium
WebDriver, follows the Page Object Model, and covers six modules: login, product
inventory, shopping cart, checkout information, checkout overview, and order
completion/logout.

- 77 automated test cases (requirement: at least 50)
- 67 passed, 10 failed defect probes, 0 skipped
- 10 documented defects, all reproducible
- HTML report with embedded failure screenshots

## Objectives

1. Build an organized automated testing framework for SauceDemo using Python, Pytest, Selenium WebDriver and the Page Object Model.
2. Cover the six major application modules with at least 50 automated test cases, including positive, negative, boundary, UI and data validation checks.
3. Implement the required Selenium and Pytest concepts from the course guidelines: fixtures, parametrization, explicit waits, exception handling, screenshots and HTML reporting.
4. Produce execution evidence: a self-contained HTML report, JUnit XML results and failure screenshots.
5. Document the test plan, test scenarios, test cases, execution results, defects and recommendations.

## Folder contents

| Folder / file | Contents |
|---|---|
| SOURCE_CODE/ | Framework: pages, tests, config, utilities, conftest.py, pytest.ini, requirements.txt |
| DOCUMENTATION/ | SRS, test plan, scenarios, test cases, execution report, defect report, summary report, user manual, technical documentation (each in Markdown and Word) |
| TEST_CASES/ | Test_Cases.csv (all 77 cases in spreadsheet form) |
| TEST_REPORTS/ | test_report.html (self-contained) and test_results.xml (JUnit) |
| SCREENSHOTS/ | Evidence screenshots from the final execution |
| BUG_REPORTS/ | One report per defect, BUG-001 to BUG-010 (Markdown and Word) |
| PRESENTATION/ | Project presentation slides |

## How to run the tests

Requirements: Python 3.x, Google Chrome, and ChromeDriver on the PATH (or set the
CHROMEDRIVER environment variable).

```
cd SOURCE_CODE
pip install -r requirements.txt
pytest
pytest --html=reports/test_report.html --self-contained-html
```

To run headless:

```
set HEADLESS=true
pytest
```

Default accounts use password `secret_sauce` (e.g. `standard_user`). See
`DOCUMENTATION/08_User_Manual.md` for the complete guide.

## Results at a glance

| Module | Cases | Passed | Failed |
|---|---|---|---|
| Login | 14 | 14 | 0 |
| Inventory | 21 | 15 | 6 |
| Cart | 15 | 14 | 1 |
| Checkout information | 13 | 10 | 3 |
| Checkout overview / order | 11 | 11 | 0 |
| Logout | 3 | 3 | 0 |
| **Total** | **77** | **67** | **10** |

Pass rate (excluding skipped): 87.01%. The ten failures are deliberate defect
probes against the SauceDemo anomaly accounts and are documented in
`DOCUMENTATION/06_Defect_Report.md`.
