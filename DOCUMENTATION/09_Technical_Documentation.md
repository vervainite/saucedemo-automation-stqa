# Technical Documentation

This document explains how the automation framework is built and why each part exists.
It is meant for the oral defense and for anyone who will maintain the project.

## 1. Architecture Overview

```
                        +----------------------------+
                        |          tests/            |
                        |  test_login.py             |
                        |  test_inventory.py         |
                        |  test_cart.py              |
                        |  test_checkout.py          |
                        |  test_order.py             |
                        |  test_logout.py            |
                        +-------------+--------------+
                                      |
                                      | uses page objects only
                                      v
                        +----------------------------+
                        |          pages/            |
                        |  LoginPage                 |
                        |  InventoryPage             |
                        |  CartPage                  |
                        |  CheckoutPage              |
                        |  CheckoutCompletePage      |
                        |  OverviewPage              |
                        +-------------+--------------+
                                      |
                                      | inherits
                                      v
                        +----------------------------+
                        |        BasePage            |
                        |  waits, clicks, typing,    |
                        |  visibility and URL checks |
                        +-------------+--------------+
                                      |
                                      v
                        +----------------------------+
                        |  Selenium WebDriver        |
                        |  Chrome / ChromeDriver     |
                        +----------------------------+

   config/config.py  --->  URL, accounts, data, timeouts, tax rate, catalogue
   utilities/helpers.py -> price parsing, screenshots, element checks
   utilities/presentation.py -> cursor, caption banner and pause for targeted runs
   utilities/walkthrough.py  -> six-account visible walkthrough show
   conftest.py       --->  browser fixture, logged-in fixture, failure hook
```

The tests never call Selenium directly. They create a page object, call a named action
such as `add_to_cart("Sauce Labs Backpack")`, and assert on data returned by the page
object. Locators live in one place, so a changed element only needs one edit.

In visible full runs (HEADLESS is false and the whole suite is selected),
`conftest.py` first plays `utilities/walkthrough.py`, the same six-account
walkthrough used by the defense demo with the cursor dot, caption banner and 1.5
second step pause. The 77 tests then run headless and print their results in the
terminal. Targeted visible runs skip the walkthrough and install
`utilities/presentation.py`, which wraps the page actions with the same cursor and
banner. Headless runs skip both and stay fast.

## 2. Page Object Model

| Class | Responsibility | Key methods |
|---|---|---|
| BasePage | Shared waits and element actions, exception handling | `find`, `click`, `click_and_wait`, `js_click`, `type`, `js_set_value`, `get_text`, `is_visible`, `is_present`, `wait_for_url` |
| LoginPage | Login form and error banner | `open`, `login`, `get_error_message`, `dismiss_error`, `is_loaded` |
| InventoryPage | Product grid, sorting, badge, menu | `get_products`, `add_to_cart`, `remove_from_cart`, `sort_by`, `open_product`, `open_cart`, `logout` |
| CartPage | Cart lines and navigation | `get_item_names`, `get_item_prices`, `remove_item`, `remove_all_items`, `continue_shopping`, `checkout` |
| CheckoutPage | Checkout information form | `fill_information`, `continue_checkout`, `cancel`, `dismiss_error` |
| CheckoutCompletePage | Order confirmation page | `get_header_text`, `back_home`, `is_loaded` |
| OverviewPage | Order summary and totals | `get_subtotal`, `get_tax`, `get_total`, `finish_order`, `cancel` |

Locator scope is important. Product controls are found inside their own product card:

```python
"//div[@class='inventory_item']"
"[.//*[contains(@class,'inventory_item_name') and normalize-space(text())='{name}']]"
"//button[starts-with(@data-test,'add-to-cart')]"
```

This prevents a test from clicking the button of the wrong product when several products
share the same button text.

Browser navigation uses `get()` to open a page, `back()` in TC-PROD-014 to return from a
product detail page to the inventory, and `refresh()` in TC-CART-008 to confirm that the
cart badge survives a page reload.

## 3. Browser Lifecycle and Fixtures

| Fixture | Scope | Purpose |
|---|---|---|
| `driver` | function | Starts Chrome, applies headless and window options, validates the driver path, quits the browser after the test |
| `login_page` | function | Returns a LoginPage bound to the driver |
| `logged_in_driver` | function | Opens the login page, signs in as `standard_user`, waits for the inventory URL |

Every test gets a fresh browser. This keeps tests independent: the cart contents of one
test cannot leak into another, and any failure is repeatable on its own.

The fixture factory also supports Firefox through the `BROWSER=firefox` environment
variable. It was not executed because Firefox is not installed on the test machine.

## 4. Synchronization Strategy

The framework never uses `time.sleep()` to wait for the page.

1. `WebDriverWait` with `expected_conditions` waits for elements to exist or become
   visible and clickable.
2. After a click that changes the page, the framework waits for the URL or for a
   specific element state.
3. `click_and_wait` closes the remaining gap. It performs the click, then waits for the
   expected result. If the result does not appear within five seconds, it re-checks the
   condition once more and then fires the element's own click handler through
   `js_click`. This covers both a dropped synthetic click and a page that had not yet
   attached its JavaScript handlers. The whole sequence repeats up to three times. If
   three attempts still do not produce the result, the test fails with the real timeout
   message.

Example from the inventory page:

```python
def add_to_cart(self, name):
    self.click_and_wait(
        (By.XPATH, self._card_button_xpath(name, "add-to-cart")),
        lambda _: (self._card_button_test_id(name) or "").startswith("remove"),
    )
```

The expected result is the button switching to Remove, so the method cannot report
success until the application really changed state.

4. `type` verifies its work. After `clear()` and `send_keys()`, it reads the field's
   value back. Headless Chrome 158 sometimes drops keyboard input on the checkout form,
   so when the value did not stick, `js_set_value` sets the text through the field's own
   input handler (`HTMLInputElement` value setter plus an `input` event) and the value
   is read back again. The whole attempt repeats up to four times. For the checkout
   form, `continue_checkout` also refills and resubmits when a validation error appears
   even though complete data was supplied.

## 5. Why the Header Uses js_click

During execution in headless Chrome 158, synthetic mouse clicks on elements in the fixed
header (cart icon, burger menu) and in the slide-out sidebar were sometimes dropped before
React handled them. The element existed, was visible and clickable, and no exception was
raised, but navigation did not happen.

For those controls the framework calls the element's own click handler:

```python
def js_click(self, locator):
    element = self.wait.until(EC.presence_of_element_located(locator))
    self.driver.execute_script("arguments[0].click();", element)
```

This still exercises the application's own handler and navigation; it only bypasses the
coordinate-based mouse dispatch. Buttons inside the page content (login, add to cart,
continue, finish, remove) start with the real `element.click()` call and fall back to
`js_click` inside `click_and_wait` when the effect does not appear.

## 6. Failure Screenshots and Reporting

`conftest.py` implements `pytest_runtest_makereport`. When a test fails during its call
phase and a driver exists, the hook:

1. Reads the live browser.
2. Saves a PNG through `utilities.helpers.take_screenshot`.
3. Base64-encodes the image and appends it to the report as an embedded extra.

Filename format:

```
test_name_YYYYmmdd_HHMMSS_random6.png
```

The timestamp and random suffix keep names unique when `pytest -n 4` runs several tests
that fail in the same second.

The report command produces two files:

```bash
pytest --html=reports/test_report.html --self-contained-html --junitxml=reports/test_results.xml
```

| File | Contents |
|---|---|
| `reports/test_report.html` | Self-contained report: summary, timings, error text, embedded screenshots |
| `reports/test_results.xml` | JUnit XML used to build the execution tables in the documentation |

## 7. Parametrization

Two data tables run one test function over several inputs: login negative cases
(TC-LOGIN-002..005) and checkout required-field validation (TC-CHK-002..005).

```python
@pytest.mark.parametrize(
    "username,password,expected_error",
    [
        ("invalid_user", PASSWORD, "Username and password do not match"),
        (STANDARD_USER, "wrong_password", "Username and password do not match"),
        ("", PASSWORD, "Username is required"),
        (STANDARD_USER, "", "Password is required"),
    ],
    ids=["TC-LOGIN-002-invalid-username", "TC-LOGIN-003-invalid-password",
         "TC-LOGIN-004-empty-username", "TC-LOGIN-005-empty-password"],
)
```

```python
@pytest.mark.parametrize(
    "first_name,last_name,postal_code,expected_error",
    [
        ("", "Estrera", "6000", "First Name is required"),
        ("Sabian", "", "6000", "Last Name is required"),
        ("Sabian", "Estrera", "", "Postal Code is required"),
        ("", "", "", "First Name is required"),
    ],
    ids=["TC-CHK-002-empty-first-name", "TC-CHK-003-empty-last-name",
         "TC-CHK-004-empty-postal-code", "TC-CHK-005-all-fields-empty"],
)
```

Each data set has its own expected message and its own test ID in the report. A failure
therefore points to the exact field that broke.

## 8. Locator Strategy

| Locator type | Where it is used | Example |
|---|---|---|
| ID | Stable form and button ids | `login-button`, `continue`, `finish` |
| Name attribute | The two login form fields | `user-name`, `password` |
| CSS selector | Data-test attributes and repeated cards | `[data-test='error']`, `.inventory_item` |
| XPath | Card-scoped product controls and named menu items | product card with a text match |
| Class name | Titles and labels | `.title`, `.summary_tax_label` |

IDs are preferred and the login fields use their name attribute. XPath is used only where
a product must be found by its own name.

## 9. Exception Handling

| Location | Handling |
|---|---|
| BasePage.is_visible / is_present | Catch TimeoutException and return False instead of crashing |
| click_and_wait | Catch TimeoutException, retry the click, re-raise after the final attempt |
| BasePage.type | Read the field value back after typing, fall back to js_set_value, retry up to four times, skip stale elements |
| CheckoutPage.continue_checkout | Refill and resubmit when complete data is followed by a validation error |
| InventoryPage.get_cart_badge_count | Treat StaleElementReferenceException as zero until the badge re-renders |
| Screenshot hook | Wrapped in try/except so a screenshot problem cannot hide the original failure |
| CartPage.get_item_names | Skip an element that goes stale during a React re-render |
| Login fixture | Wait for the inventory URL after submitting credentials |

## 10. Markers and Configuration

`pytest.ini` registers every marker so `--strict-markers` style checks and filtered runs
work cleanly. Tests can be selected by marker (`-m login`, `-m negative`), by module path
(`tests/test_cart.py`), or excluded (`-m "not defect_probe"`).

| Setting | Value | Reason |
|---|---|---|
| `testpaths` | `tests` | Plain `pytest` runs the suite |
| `addopts` | `--no-header -v --tb=no -ra` | Pass/fail lines only, no header or tracebacks |
| `pythonpath` | `.` | Imports such as `pages.login_page` work from the project root |

## 11. Defect Probes

SauceDemo ships accounts whose names describe their behaviour. The suite tests the
documented expectation for those accounts and records the result:

| Test | Account | Expected | Observed |
|---|---|---|---|
| TC-PROD-016 | problem_user | Six distinct product images | One image reused for all six products |
| TC-PROD-017 | problem_user | Remove clears the item | Remove on the grid does nothing |
| TC-PROD-018 | problem_user | Sorting Z to A reorders the grid | Grid order does not change |
| TC-PROD-019 | visual_user | Prices match the catalogue | Random wrong prices are shown on the cards |
| TC-PROD-020 | visual_user | Backpack card shows the Backpack image | Backpack card uses the sl-404 placeholder image |
| TC-PROD-021 | problem_user | Backpack opens the Backpack detail page | Detail page opens Sauce Labs Fleece Jacket |
| TC-CART-014 | error_user | Item can be added to the cart | Passes, item is shown correctly |
| TC-CART-015 | visual_user | Checkout button aligns with Continue Shopping | Checkout button sits at the top of the page (y=0) |
| TC-CHK-011 | error_user | Form stays on the information page with a Last Name error | Continue opens the overview with Last Name empty |
| TC-CHK-012 | error_user | Last Name accepts typed text | Last Name field stays empty |
| TC-CHK-013 | problem_user | Typed checkout information is kept | Form shows ['Estrera', '', '6000'] instead of the typed values |

These are intentional demonstration behaviours, not production defects. They are reported
separately so the main regression suite stays meaningful.

## 12. Adding a New Test

1. If the page is new, add a page class in `pages/` that inherits `BasePage`.
2. Add locators as class constants and actions as methods that wait for their result.
3. Add the test to the correct module in `tests/`, name it with its TC ID, and mark it.
4. Use the `driver` or `logged_in_driver` fixture. Do not create a browser inside a test.
5. Assert on page-object data, not on raw WebElements.
6. Run `pytest tests/test_your_module.py` and then the full suite.

## 13. Parallel Execution

`pytest-xdist` starts one browser per worker. Because each test has its own driver and
screenshots are uniquely named, no shared state exists between workers. The final
defense run can use either the sequential command or `pytest -n 4`; the report looks the
same in both cases.
