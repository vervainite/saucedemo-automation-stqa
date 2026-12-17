# User Manual

This manual explains how to install, run and read the SauceDemo test framework.

## 1. What you need

| Requirement | Details |
|---|---|
| Operating system | Windows 10 or newer |
| Python | 3.10 or newer, available as `python` in the terminal |
| Browser | Google Chrome, current version |
| Driver | ChromeDriver with the same major version as Chrome |
| Internet | Required, the tests run against https://www.saucedemo.com/ |
| Editor (optional) | Visual Studio Code |

## 2. Installation

1. Open a terminal in `SOURCE_CODE`.
2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

3. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Make ChromeDriver available:
   - Put `chromedriver.exe` in a known folder and run `set CHROMEDRIVER=C:\path\to\chromedriver.exe`, or
   - Put the folder on `PATH`, or
   - Do nothing and let Selenium Manager find or download a matching driver.

   To check the Chrome version, open Chrome and go to `chrome://version/`. The driver
   version must share the same first three numbers, for example Chrome 158.0.8127.108
   with ChromeDriver 158.0.8127.107.

## 3. Running the tests

The simplest option: double-click `SOURCE_CODE\run_tests.bat`. It checks Python and
the required packages, installs anything missing, runs the suite, saves both reports,
and opens the HTML report at the end. Add `headless` as an argument to hide the
browser window:

```
run_tests.bat headless
```

If you prefer the command line, all commands below are run from `SOURCE_CODE`.

| Goal | Command |
|---|---|
| Run everything with a visible browser | `pytest` |
| Run everything headless | `set HEADLESS=true` then `pytest` |
| Run one module | `pytest tests/test_login.py` |
| Run one test | `pytest tests/test_cart.py::test_tc_cart_005_remove_all_products_empties_cart` |
| Run by marker | `pytest -m negative` |
| Run four workers in parallel | `pytest -n 4` |
| Create the HTML report | `pytest --html=reports/test_report.html --self-contained-html` |
| Create the HTML report and XML | `pytest --html=reports/test_report.html --self-contained-html --junitxml=reports/test_results.xml` |
| Retry tests after a network hiccup | `pytest --reruns 2 --reruns-delay 2` |

Terminal notes:

- When Chrome is visible, each step is shown like the defense demo: a cursor dot and
  highlight ring move to the control, a caption banner names the step, and the step
  pauses 1.5 seconds before the action. Headless runs skip the effect and finish faster.
- Every test prints one PASSED or FAILED line, already enabled in `pytest.ini`.
- `-ra` prints a short summary of non-passing tests, already enabled.
- Tracebacks are turned off by default so only pass/fail results show; add
  `--tb=short` on the command line when the full error detail is needed.
- A failed test writes a PNG file to `screenshots/` automatically.
- The exit code is 0 when all tests pass and 1 when at least one test fails, so ten
  failures are expected in a normal run.

## 4. Reading the HTML report

1. Open `reports/test_report.html` in Chrome.
2. The header shows the totals for passed, failed and skipped tests.
3. Click a test name to see its steps, error message and, for failures, the screenshot
   that was captured at the moment of failure.
4. Use the environment block to confirm the Python, Chrome and Selenium versions of the
   run.

## 5. Markers

| Marker | Meaning |
|---|---|
| smoke | Core happy paths |
| negative | Invalid input and access control |
| ui | Visible element and layout checks |
| data | Prices, totals and quantities |
| login, inventory, cart, checkout, overview, order, logout | Module filters |
| defect_probe | Tests that observe the special accounts |

Example: `pytest -m "negative and not defect_probe"` runs only the ordinary negative tests.

## 6. Special accounts

The password for every account is `secret_sauce`.

- `standard_user` is the normal shopping account.
- `locked_out_user` is rejected at login.
- `problem_user` logs in but shows intentional problems: duplicate product images, a
  Remove button that does not work on the inventory grid, sorting that does nothing,
  a product name that opens the wrong detail page, and checkout fields that drop or
  change typed information.
- `performance_glitch_user` logs in and works, but every page is slow (about 6 seconds
  for the login redirect).
- `error_user` can shop, but the Last Name field on checkout information does not
  accept typed text, and Continue still moves to the overview with Last Name empty.
- `visual_user` logs in normally; differences are visual only: wrong prices on the
  inventory cards, a wrong Backpack image, and a Checkout button that overlaps the
  header on the cart page. Login is checked by TC-LOGIN-014; the visual anomalies are
  checked by defect probes.

The tests for these accounts are marked `defect_probe`. Their failures are expected and
are explained in the bug reports.

## 7. Troubleshooting

| Problem | Cause | Fix |
|---|---|---|
| `SessionNotCreatedException` or driver version error | Chrome and ChromeDriver do not match | Download the matching driver from the Chrome for Testing page and set `CHROMEDRIVER` |
| Browser does not open | Running headless without noticing | Unset `HEADLESS` or set it to `false` |
| Tests time out on the login page | No internet or SauceDemo is down | Check the site in a browser and rerun |
| Click does nothing on the cart icon | Known headless issue with the fixed header | The framework already uses `js_click` for header and menu links; do not replace it with a plain click |
| Checkout fields stay empty in headless mode | Headless Chrome drops keyboard input on the checkout form | The framework keeps `send_keys` first and falls back to `js_set_value`; do not remove the fallback |
| Screenshots missing | The test failed before a browser existed | Only tests with a browser can capture screenshots |
| Report has broken images | The report was opened from another machine | Use the self-contained report option, which embeds the images |

## 8. Project layout

```
SOURCE_CODE/
├── config/       settings and test data
├── pages/        page object classes
├── tests/        automated test cases
├── utilities/    helper functions
├── reports/      generated HTML and XML
├── screenshots/  failure evidence
├── conftest.py   fixtures and hooks
└── pytest.ini    configuration
```

## 9. Uninstalling or resetting

Delete the `.venv` folder to remove the installed packages, and delete the contents of
`reports/` and `screenshots/` to clear generated evidence. Neither action touches the
source code.
