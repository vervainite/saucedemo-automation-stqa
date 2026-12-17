# SauceDemo Automation Project

Automated web application testing of [SauceDemo](https://www.saucedemo.com/) using
Python, Pytest and Selenium WebDriver, built with the Page Object Model (POM).

This project was made for the IT-TESTQUA31 final project: *Design and Implementation of an
Automated Software Testing Framework Using Python, Pytest, and Selenium WebDriver: A Case
Study of the SauceDemo E-Commerce Application*.

## What the framework covers

- 77 automated test cases across the six SauceDemo modules: login, inventory, cart,
  checkout information, checkout overview and order completion/logout.
- Positive, negative, boundary, UI, data validation and regression checks.
- Page Object Model with one class per page and a shared `BasePage`.
- Pytest fixtures for browser setup and teardown.
- Parametrized invalid-login and required-field validation data sets.
- Explicit waits (`WebDriverWait`) for every dynamic element.
- Automatic screenshot capture on failure, embedded in the HTML report.
- HTML report and JUnit XML output.
- Optional parallel execution with pytest-xdist.

## Requirements

- Python 3.10 or newer (tested on Python 3.14.6)
- Google Chrome (tested on Chrome 158)
- ChromeDriver matching the installed Chrome version

Python packages are listed in `requirements.txt`:

| Package | Version |
|---|---|
| selenium | 4.52.0 |
| pytest | 9.2.0 |
| pytest-html | 4.2.0 |
| pytest-xdist | 3.9.0 |
| pytest-rerunfailures | 16.7 |

## Setup

```bash
cd SOURCE_CODE
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

If ChromeDriver is not on your PATH, point the framework to it:

```bash
set CHROMEDRIVER=C:\path\to\chromedriver.exe
```

Selenium Manager can also download a matching driver automatically when `CHROMEDRIVER`
is not set.

## Running the tests

The fastest way: double-click `run_tests.bat`. It checks Python and the packages
(installing them if needed), runs all 77 tests with a visible Chrome window, writes
the HTML and XML reports, and opens the report when it finishes. To run without a
browser window:

```bash
run_tests.bat headless
```

Run everything from the command line instead:

```bash
pytest
```

Run without a visible browser:

```bash
set HEADLESS=true
pytest
```

Run one module:

```bash
pytest tests/test_login.py
pytest tests/test_cart.py
```

Run only negative tests or only smoke tests:

```bash
pytest -m negative
pytest -m smoke
```

Generate the HTML report:

```bash
pytest --html=reports/test_report.html --self-contained-html
```

Generate the HTML report plus JUnit XML:

```bash
pytest --html=reports/test_report.html --self-contained-html --junitxml=reports/test_results.xml
```

Every pytest run writes `reports/test_report.html` and `reports/test_results.xml`
automatically and opens the HTML report in Chrome when the run finishes. Failure
screenshots go to `screenshots/` and are embedded in the HTML report. Pass
`--html` / `--junitxml` only when you want a different report path or extra
options.

Run in parallel (faster on multi-core machines):

```bash
pytest -n 4
```

If your network drops a request while the suite runs, Pytest can retry the failed
test automatically:

```bash
pytest --reruns 2 --reruns-delay 2
```

The ten defect probes still fail on every retry, because the application itself
misbehaves for those accounts.

The terminal output is kept minimal by default: one PASSED / FAILED line per test
plus a short summary of non-passing tests and the final counts (set in `pytest.ini`,
with tracebacks off). Add `--tb=short` for short tracebacks or `-q` for dots only.

Visible full runs (the default `pytest`) first play the same six-account walkthrough
as the defense demo: one Chrome window opens and shows the negative login,
locked_out_user, standard_user, problem_user, performance_glitch_user, error_user
and visual_user with the teal cursor dot, highlight ring, caption banner and 1.5
second pauses (`DEMO_PAUSE` changes the pause). The 77 tests then run headless and
print their PASSED / FAILED lines in the terminal. Targeted visible runs (a single
file, test, or `-k` selection) skip the walkthrough and show the cursor and banner
on each test step instead. Headless runs skip the walkthrough and stay fast.

## Project structure

```
SOURCE_CODE/
├── config/
│   └── config.py              URL, credentials, timeouts, expected catalogue data
├── pages/
│   ├── base_page.py           shared waits and element actions
│   ├── login_page.py          login form and error banner
│   ├── inventory_page.py      product grid, sorting, cart badge, menu
│   ├── cart_page.py           cart lines, quantities, checkout button
│   ├── checkout_page.py       checkout information and order complete pages
│   └── overview_page.py       order summary, totals, finish and cancel
├── tests/
│   ├── test_login.py          TC-LOGIN-001 .. 014
│   ├── test_inventory.py      TC-PROD-001 .. 021
│   ├── test_cart.py           TC-CART-001 .. 015
│   ├── test_checkout.py       TC-CHK-001 .. 013
│   ├── test_order.py          TC-OVR-001 .. 007, TC-ORD-001 .. 003, 006
│   └── test_logout.py         TC-ORD-004, 005, 007
├── utilities/
│   ├── helpers.py             price parsing, screenshot capture, element checks
│   ├── presentation.py        cursor, capsule banner and pause for targeted runs
│   └── walkthrough.py         six-account visible walkthrough show
├── reports/                   generated HTML report and JUnit XML
├── screenshots/               failure screenshots
├── conftest.py                browser fixtures and failure screenshot hook
├── pytest.ini                 pytest configuration and markers
├── requirements.txt
├── run_tests.bat              one-click runner with report opening
├── README.md
└── .gitignore
```

## Test accounts

All accounts use the password `secret_sauce`.

| Username | Expected behaviour |
|---|---|
| standard_user | Normal shopping flow, all tests pass |
| locked_out_user | Login is rejected with a locked out error |
| problem_user | Logs in; shows intentional anomalies (images, sorting, remove, product detail, checkout form) |
| performance_glitch_user | Logs in, but every action is slower |
| error_user | Logs in; Last Name rejects typing and checkout validation is bypassed |
| visual_user | Logs in; wrong prices, Backpack placeholder image, misplaced Checkout button (TC-PROD-019, 020, TC-CART-015) |

The `defect_probe` tests in the suite follow the instructor note in the project
guidelines: they record how the special accounts behave instead of treating every
unexpected result as a normal-account bug. Ten of them fail on purpose (BUG-001 to
BUG-010); TC-CART-014 passes because error_user can still add to the cart. The ten
failures are explained in the documentation and bug reports.

## Reports and evidence

- HTML report: `reports/test_report.html` (failure screenshots embedded)
- JUnit XML: `reports/test_results.xml`
- Failure screenshots: `screenshots/`

## Test case mapping

| Module | Test IDs | Tests |
|---|---|---|
| Login and authentication | TC-LOGIN-001 .. TC-LOGIN-014 | 14 |
| Product inventory | TC-PROD-001 .. TC-PROD-021 | 21 |
| Shopping cart | TC-CART-001 .. TC-CART-015 | 15 |
| Checkout information | TC-CHK-001 .. TC-CHK-013 | 13 |
| Checkout overview and order | TC-OVR-001 .. TC-OVR-007, TC-ORD-001 .. TC-ORD-003, TC-ORD-006 | 11 |
| Logout and access control | TC-ORD-004, TC-ORD-005, TC-ORD-007 | 3 |
| **Total** | | **77** |

## Author

ESTRERA, JOHN SABIAN B. - BSIT-3A
