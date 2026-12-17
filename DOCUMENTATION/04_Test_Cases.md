# Test Cases

**Project:** SauceDemo automated testing (IT-TESTQUA31 final project)

**Student:** ESTRERA, JOHN SABIAN B. - BSIT-3A

**Execution date:** 15 December 2026

The Status column shows the result of the final automated run recorded in
`05_Test_Execution_Report.md`. The Actual Result column records what the test observed
in that run, and Remarks points to the defect report and screenshot for failed cases.
Every test case is automated in `SOURCE_CODE/tests/`.
All blocks use the standard precondition that Google Chrome is open on SauceDemo through
the test framework.

## 1. Login and Authentication

| ID | Scenario | Preconditions | Test Data | Steps | Expected Result | Actual Result | Status | Remarks |
|---|---|---|---|---|---|---|---|---|
| TC-LOGIN-001 | Login with valid credentials | Login page open | standard_user / secret_sauce | Enter username and password, click Login | Inventory page opens | Redirected to inventory.html with the product grid shown | PASS | None |
| TC-LOGIN-002 | Login with invalid username | Login page open | invalid_user / secret_sauce | Enter credentials, click Login | "Username and password do not match" error, no redirect | Stayed on login page, error shown: "Username and password do not match" | PASS | None |
| TC-LOGIN-003 | Login with invalid password | Login page open | standard_user / wrong_password | Enter credentials, click Login | "Username and password do not match" error, no redirect | Stayed on login page, error shown: "Username and password do not match" | PASS | None |
| TC-LOGIN-004 | Login with empty username | Login page open | empty / secret_sauce | Leave username blank, click Login | "Username is required" error | Error shown: "Username is required" | PASS | None |
| TC-LOGIN-005 | Login with empty password | Login page open | standard_user / empty | Leave password blank, click Login | "Password is required" error | Error shown: "Password is required" | PASS | None |
| TC-LOGIN-006 | Login with locked out account | Login page open | locked_out_user / secret_sauce | Enter credentials, click Login | "Sorry, this user has been locked out" error | Error shown: "Sorry, this user has been locked out" | PASS | None |
| TC-LOGIN-007 | Login with both fields empty | Login page open | empty / empty | Click Login without typing | "Username is required" validation error | Error shown: "Username is required" | PASS | None |
| TC-LOGIN-008 | Login page UI | Login page open | none | Inspect logo, fields, button, credentials note | All elements are visible | Logo, username field, password field, Login button, accepted usernames note and password hint all visible | PASS | None |
| TC-LOGIN-009 | Dismiss error banner | Login page open | invalid_user / secret_sauce | Trigger the error, click the close icon | Error banner disappears | Error banner closed and no longer displayed | PASS | None |
| TC-LOGIN-010 | Password field masking | Login page open | none | Read the type attribute of the password field | Type is "password" | Password field type attribute is "password" | PASS | None |
| TC-LOGIN-011 | problem_user login | Login page open | problem_user / secret_sauce | Enter credentials, click Login | Inventory page opens | problem_user reached inventory.html | PASS | None |
| TC-LOGIN-012 | Login page title | Login page open | none | Read the browser title | Title is "Swag Labs" | Browser title is "Swag Labs" | PASS | None |
| TC-LOGIN-013 | performance_glitch_user login | Login page open | performance_glitch_user / secret_sauce | Enter credentials, click Login | Inventory page opens within 30 seconds | performance_glitch_user reached inventory.html within the 30 second wait | PASS | None |
| TC-LOGIN-014 | visual_user login | Login page open | visual_user / secret_sauce | Enter credentials, click Login | Inventory page opens | visual_user reached inventory.html and the page title is "Products" | PASS | None |

## 2. Product Inventory

| ID | Scenario | Preconditions | Test Data | Steps | Expected Result | Actual Result | Status | Remarks |
|---|---|---|---|---|---|---|---|---|
| TC-PROD-001 | Inventory page loading | standard_user logged in | none | Read URL and page title | inventory.html and title "Products" | URL is inventory.html and page title is "Products" | PASS | None |
| TC-PROD-002 | Product count | Inventory page open | none | Count product cards | Six products are listed | 6 product cards found | PASS | None |
| TC-PROD-003 | Product names | Inventory page open | catalogue list | Read all product names | Names match the expected catalogue | All 6 product names matched the expected catalogue | PASS | None |
| TC-PROD-004 | Product prices | Inventory page open | catalogue prices | Read name and price pairs | Prices match the catalogue | All 6 product prices matched the catalogue | PASS | None |
| TC-PROD-005 | Add one product | Inventory page open | Sauce Labs Backpack | Click Add to cart | Badge shows 1 | Cart badge shows 1 | PASS | None |
| TC-PROD-006 | Add multiple products | Inventory page open | Backpack, Bike Light, Onesie | Click Add to cart on each | Badge shows 3 | Cart badge shows 3 | PASS | None |
| TC-PROD-007 | Remove product from inventory | Two products added | Backpack, Onesie | Click Remove on Backpack | Badge shows 1, button text returns to Add to cart | Cart badge shows 1 and button text changed back to "Add to cart" | PASS | None |
| TC-PROD-008 | Sort products A to Z | Inventory page open | none | Select Name (A to Z) | Names are in ascending alphabetical order | Product names in ascending A to Z order | PASS | None |
| TC-PROD-009 | Sort products Z to A | Inventory page open | none | Select Name (Z to A) | Names are in descending alphabetical order | Product names in descending Z to A order | PASS | None |
| TC-PROD-010 | Sort price low to high | Inventory page open | none | Select Price (low to high) | Prices are ascending | Prices ascending, from 7.99 to 49.99 | PASS | None |
| TC-PROD-011 | Sort price high to low | Inventory page open | none | Select Price (high to low) | Prices are descending | Prices descending, from 49.99 to 7.99 | PASS | None |
| TC-PROD-012 | Product images | Inventory page open | none | Read image sources and alt text | Six distinct http image sources, every alt text set | 6 distinct http image sources found; all 6 alt attributes non-empty | PASS | None |
| TC-PROD-013 | Add button becomes Remove | Inventory page open | Sauce Labs Onesie | Click Add to cart, read the button text | Button text is Remove | Button text changed to "Remove" | PASS | None |
| TC-PROD-014 | Product detail page | Inventory page open | Sauce Labs Fleece Jacket | Click the product name, then go back | inventory-item.html opens with the same product name; Back returns to the inventory | inventory-item.html opened showing "Sauce Labs Fleece Jacket"; Back returned to the inventory page | PASS | None |
| TC-PROD-015 | Sidebar menu | Inventory page open | none | Click the burger menu | Sidebar shows Logout and Reset links | Sidebar opened with Logout and Reset App State links visible | PASS | None |
| TC-PROD-016 | problem_user images | problem_user logged in | none | Read all image sources | Six distinct images are shown | Only 1 unique image source found across 6 products; all cards show the same image | FAIL | Defect probe, BUG-001. Screenshot: SCREENSHOTS/TC-PROD-016_problem_user_images.png |
| TC-PROD-017 | problem_user remove | problem_user logged in | Sauce Labs Backpack | Add the product, click Remove | The item leaves the cart, badge becomes 0 | Cart badge stayed at 1 after clicking Remove; product was not removed | FAIL | Defect probe, BUG-002. Screenshot: SCREENSHOTS/TC-PROD-017_problem_user_remove.png |
| TC-PROD-018 | problem_user sorting | problem_user logged in | none | Select Name (Z to A) | Grid switches to descending order | Grid order did not change after selecting Name (Z to A); first product remained Sauce Labs Backpack | FAIL | Defect probe, BUG-003. Screenshot: SCREENSHOTS/TC-PROD-018_problem_user_sorting.png |
| TC-PROD-019 | visual_user prices | visual_user logged in | catalogue prices 29.99, 9.99, 15.99, 49.99, 7.99, 15.99 | Read the price of every product card | Prices match the catalogue | Inventory cards showed $94.66, $66.16, $38.81, $46.07, $90.86 and $21.98 instead of the catalogue prices; the wrong prices change on every login | FAIL | Defect probe, BUG-007. Screenshot: SCREENSHOTS/TC-PROD-019_visual_user_prices.png |
| TC-PROD-020 | visual_user Backpack image | visual_user logged in | Sauce Labs Backpack | Read the Backpack image source | Source contains "sauce-backpack" | Backpack image source was https://www.saucedemo.com/assets/sl-404-Cq1a9k9X.jpg (a pug placeholder) | FAIL | Defect probe, BUG-008. Screenshot: SCREENSHOTS/TC-PROD-020_visual_user_backpack_image.png |
| TC-PROD-021 | problem_user product detail | problem_user logged in | Sauce Labs Backpack | Click the product name, read the detail page name | Detail page shows Sauce Labs Backpack | Detail page opened inventory-item.html?id=5 showing Sauce Labs Fleece Jacket | FAIL | Defect probe, BUG-010. Screenshot: SCREENSHOTS/TC-PROD-021_problem_user_detail.png |

## 3. Shopping Cart

| ID | Scenario | Preconditions | Test Data | Steps | Expected Result | Actual Result | Status | Remarks |
|---|---|---|---|---|---|---|---|---|
| TC-CART-001 | Open empty cart | standard_user logged in, empty cart | none | Click the cart icon | Cart page opens with zero items and no badge | Cart page opened with 0 items and no badge | PASS | None |
| TC-CART-002 | Selected product | Backpack added | Sauce Labs Backpack | Open the cart | Backpack is listed | Cart listed Sauce Labs Backpack | PASS | None |
| TC-CART-003 | Product price | Backpack added | $29.99 | Open the cart, read the price | Price shows $29.99 | Price shown as $29.99 | PASS | None |
| TC-CART-004 | Remove product from cart | Backpack and Onesie added | Backpack | Remove Backpack | Only Onesie remains | Backpack removed; only Sauce Labs Onesie remained | PASS | None |
| TC-CART-005 | Remove all products | Two products in cart | both names | Remove every line | Cart is empty and the badge is hidden | Cart empty with 0 items and badge hidden | PASS | None |
| TC-CART-006 | Continue shopping | One product in cart | none | Click Continue Shopping | Inventory page opens | Returned to inventory.html | PASS | None |
| TC-CART-007 | Proceed to checkout | One product in cart | none | Click Checkout | Checkout information page opens | checkout-step-one.html opened | PASS | None |
| TC-CART-008 | Badge persists | Two products in cart | none | Continue shopping, read the badge, refresh the page, read the badge | Badge still shows 2 after continuing and after refresh | Badge showed 2 before and after refresh | PASS | None |
| TC-CART-009 | Multiple products listed | Three products in cart | Backpack, Bike Light, Onesie | Open the cart | Three lines are listed | 3 product lines listed: Backpack, Bike Light, Onesie | PASS | None |
| TC-CART-010 | Product quantities | Two products in cart | none | Read quantity labels | Each line shows quantity 1 | Each line shows quantity "1" | PASS | None |
| TC-CART-011 | Cart page title | Cart open | none | Read the page title | Title is "Your Cart" | Page title is "Your Cart" | PASS | None |
| TC-CART-012 | Checkout buttons visible | Cart open | none | Inspect the buttons | Checkout and Continue Shopping are visible | Checkout and Continue Shopping buttons visible | PASS | None |
| TC-CART-013 | Prices match catalogue | Backpack and Onesie in cart | 29.99 and 7.99 | Read cart prices | 29.99 and 7.99 | Cart prices matched 29.99 and 7.99 | PASS | None |
| TC-CART-014 | error_user cart | error_user logged in | Sauce Labs Backpack | Add the product, open the cart | Product and badge are shown | error_user added the Backpack; cart lists it and the badge is shown | PASS | None |
| TC-CART-015 | visual_user checkout button position | visual_user logged in, Backpack in cart | none | Compare the Checkout and Continue Shopping button positions | Both buttons sit on the same footer row | Checkout button sat at y=0 overlapping the header; Continue Shopping sat at y=392 | FAIL | Defect probe, BUG-009. Screenshot: SCREENSHOTS/TC-CART-015_visual_user_checkout_button.png |

## 4. Checkout Information

| ID | Scenario | Preconditions | Test Data | Steps | Expected Result | Actual Result | Status | Remarks |
|---|---|---|---|---|---|---|---|---|
| TC-CHK-001 | Valid customer information | Backpack in cart, checkout page open | Sabian / Estrera / 6000 | Fill all fields, click Continue | Overview page opens | checkout-step-two.html overview opened | PASS | None |
| TC-CHK-002 | Empty first name | Checkout page open | empty / Estrera / 6000 | Click Continue | "First Name is required" error | Error shown: "First Name is required"; stayed on checkout-step-one.html | PASS | None |
| TC-CHK-003 | Empty last name | Checkout page open | Sabian / empty / 6000 | Click Continue | "Last Name is required" error | Error shown: "Last Name is required" | PASS | None |
| TC-CHK-004 | Empty postal code | Checkout page open | Sabian / Estrera / empty | Click Continue | "Postal Code is required" error | Error shown: "Postal Code is required" | PASS | None |
| TC-CHK-005 | All fields empty | Checkout page open | empty / empty / empty | Click Continue | "First Name is required" error | Error shown: "First Name is required" | PASS | None |
| TC-CHK-006 | Numeric postal code | Checkout page open | Sabian / Estrera / 6000 | Fill fields, click Continue | Overview page opens | Overview opened with postal code 6000 | PASS | None |
| TC-CHK-007 | Cancel checkout information | Checkout page open | none | Click Cancel | Cart page opens | Cancel returned to cart.html | PASS | None |
| TC-CHK-008 | Dismiss validation error | Checkout page open | empty first name | Trigger the error, click the close icon | Error banner disappears | Error banner closed and no longer displayed | PASS | None |
| TC-CHK-009 | Checkout page title | Checkout page open | none | Read the page title | "Checkout: Your Information" | Page title is "Checkout: Your Information" | PASS | None |
| TC-CHK-010 | Name with space | Checkout page open | Sabian John / Estrera / 6000 | Fill fields, click Continue | Overview page opens | First name "Sabian John" accepted; overview opened | PASS | None |
| TC-CHK-011 | error_user blank Last Name | error_user on checkout page | Sabian / Estrera / 6000 | Fill fields, click Continue | Form stays on checkout-step-one.html with "Last Name is required" | Last Name stayed empty, yet Continue opened checkout-step-two.html (Checkout: Overview) with no validation message | FAIL | Defect probe, BUG-004. Screenshot: SCREENSHOTS/TC-CHK-011_error_user_continue.png |
| TC-CHK-012 | error_user Last Name input | error_user on checkout page | Sabian / Estrera / 6000 | Fill all fields, read the Last Name value | Fields show Sabian, Estrera and 6000 | Form showed ['Sabian', '', '6000'] after typing the customer information | FAIL | Defect probe, BUG-005. Screenshot: SCREENSHOTS/TC-CHK-012_error_user_last_name.png |
| TC-CHK-013 | problem_user checkout form | problem_user on checkout page | Sabian / Estrera / 6000 | Fill all fields, read the field values | Fields show Sabian, Estrera and 6000 | Form showed ['Estrera', '', '6000'] after typing the customer information | FAIL | Defect probe, BUG-006. Screenshot: SCREENSHOTS/TC-CHK-013_problem_user_checkout_fields.png |

## 5. Checkout Overview and Order Completion

| ID | Scenario | Preconditions | Test Data | Steps | Expected Result | Actual Result | Status | Remarks |
|---|---|---|---|---|---|---|---|---|
| TC-OVR-001 | Checkout item list | Two products in cart, on overview | Backpack and Bike Light | Read the overview list | Both items are listed | Overview listed Sauce Labs Backpack and Sauce Labs Bike Light | PASS | None |
| TC-OVR-002 | Item total | On overview | 29.99 + 9.99 | Read the item total | 39.98 | Item total displayed $39.98 | PASS | None |
| TC-OVR-003 | Tax calculation | On overview | 8 percent | Read the tax | 3.20 | Tax displayed $3.20 | PASS | None |
| TC-OVR-004 | Final total | On overview | 39.98 + 3.20 | Read the total | 43.18 | Total displayed $43.18 | PASS | None |
| TC-OVR-005 | Cancel overview | On overview | none | Click Cancel | Inventory page opens | Cancel returned to inventory.html | PASS | None |
| TC-OVR-006 | Finish order | On overview | none | Click Finish | Confirmation page opens | checkout-complete.html opened | PASS | None |
| TC-OVR-007 | Payment and shipping | On overview | none | Read the information block | SauceCard #31337 and Free Pony Express Delivery | Payment: SauceCard #31337; Shipping: Free Pony Express Delivery! | PASS | None |
| TC-ORD-001 | Complete transaction | standard_user logged in | Backpack | Add to cart, checkout, fill information, finish | Confirmation page opens | Purchase finished on checkout-complete.html | PASS | None |
| TC-ORD-002 | Success message | Order finished | none | Read the confirmation header | "Thank you for your order!" | Header shows "Thank you for your order!" | PASS | None |
| TC-ORD-003 | Back home | Order finished | none | Click Back Home | Inventory page opens | Back Home returned to inventory.html | PASS | None |
| TC-ORD-006 | Cart cleared after order | Order finished | none | Check the header for a badge | No cart badge is shown | No cart badge shown in the header | PASS | None |

## 6. Logout and Access Control

| ID | Scenario | Preconditions | Test Data | Steps | Expected Result | Actual Result | Status | Remarks |
|---|---|---|---|---|---|---|---|---|
| TC-ORD-004 | Logout | standard_user logged in | none | Open the menu, click Logout | Login page opens | Logout returned to the login page | PASS | None |
| TC-ORD-005 | Access inventory after logout | Logged out | inventory.html URL | Open the inventory URL directly | Redirect to login with the access denied error | Opening inventory.html redirected to login with error "...when you are logged in" | PASS | None |
| TC-ORD-007 | Sidebar logout link | standard_user logged in | none | Open the burger menu | Logout and Reset links are visible | Sidebar shows Logout and Reset App State links | PASS | None |

## Summary

| Result | Count |
|---|---|
| Total test cases | 77 |
| Passed | 67 |
| Failed | 10 |
| Skipped | 0 |
| Pass rate (excluding skipped) | 87.01 percent |

The ten failures are the defect probes for the special accounts. They are explained in
`06_Defect_Report.md`.
