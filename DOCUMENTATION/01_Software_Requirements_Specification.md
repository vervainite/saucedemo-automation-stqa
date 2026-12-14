# Software Requirements Specification

**Project:** Design and Implementation of an Automated Software Testing Framework Using Python, Pytest, and Selenium WebDriver: A Case Study of the SauceDemo E-Commerce Application

**Course:** IT-TESTQUA31 - Testing and Quality Assurance

**Student:** ESTRERA, JOHN SABIAN B. - BSIT-3A

**Date:** 13 December 2026

## 1. Introduction

### 1.1 Purpose

This document states the functional and non-functional requirements of the automated
testing framework and of the application under test, SauceDemo. It is the basis for the
test plan, test cases and execution reports in this project.

### 1.2 Scope

The project delivers a Python test framework that drives SauceDemo in Google Chrome through
Selenium WebDriver and Pytest. The framework covers six modules: login, product inventory,
shopping cart, checkout information, checkout overview, and order completion/logout. It
produces an HTML report, JUnit XML results, and failure screenshots.

The project does not build or modify SauceDemo. It only tests the public site.

### 1.3 Definitions

| Term | Meaning |
|---|---|
| SUT | System under test, the SauceDemo web application |
| POM | Page Object Model, a design pattern that keeps page locators and actions in separate classes |
| TC | Test case |
| FR | Functional requirement |
| NFR | Non-functional requirement |
| WebDriverWait | Selenium explicit wait that polls a condition until it is true or a timeout is reached |
| Fixture | A Pytest function that prepares and cleans up resources for tests |
| Parametrization | Running one test function with several data sets |
| Defect probe | A test written to observe the documented behaviour of a special SauceDemo account |

### 1.4 References

1. IT-TESTQUA31 Final Project Guidelines, Mr. Joie Velasco.
2. SauceDemo website, https://www.saucedemo.com/.
3. Selenium WebDriver documentation, https://www.selenium.dev/documentation/.
4. Pytest documentation, https://docs.pytest.org/.

## 2. Overall Description

### 2.1 Product perspective

SauceDemo is a demonstration e-commerce site by Sauce Labs (Swag Labs). It has a login
page, a product inventory page with six products, a shopping cart, a three-step checkout,
and a logout action. The site ships with several test accounts whose names describe their
intended behaviour, such as `locked_out_user` and `problem_user`. The site is used here as
the SUT for an automated regression suite.

### 2.2 User classes

| User | Description |
|---|---|
| QA student | Writes and runs the automated tests, reads the reports |
| Instructor | Reviews the framework, test design and results |
| Future maintainer | Adds tests using the POM classes and helpers |

### 2.3 Operating environment

| Item | Value |
|---|---|
| Operating system | Windows 10 (build 10.0.26300) |
| Browser | Google Chrome 158.0.8127.108 |
| Browser driver | ChromeDriver 158.0.8127.107 |
| Language | Python 3.14.6 |
| Test framework | Pytest 9.2.0 |
| Browser automation | Selenium 4.52.0 |
| Report plugins | pytest-html 4.2.0, pytest-xdist 3.9.0, pytest-rerunfailures 16.7 |
| Editor | Visual Studio Code |
| Version control | Git and GitHub |

### 2.4 Constraints

1. The tests depend on the public SauceDemo site, so they need an internet connection.
2. SauceDemo does not provide an API. All checks go through the browser user interface.
3. The special accounts intentionally misbehave. Their results must be recorded, not
   treated as ordinary application bugs.
4. ChromeDriver must match the installed Chrome version.

### 2.5 Assumptions

1. The six `standard_user` products, names and prices do not change during the test run.
2. The tax rate stays at 8 percent.
3. The public test accounts and the password `secret_sauce` stay available.
4. The machine has enough memory to run one Chrome session per test.

## 3. Functional Requirements

### 3.1 Login and authentication

| ID | Requirement | Priority |
|---|---|---|
| FR-LOGIN-01 | Valid credentials must open the inventory page | High |
| FR-LOGIN-02 | An unknown username must show an authentication error | High |
| FR-LOGIN-03 | A wrong password must show an authentication error | High |
| FR-LOGIN-04 | An empty username must show "Username is required" | High |
| FR-LOGIN-05 | An empty password must show "Password is required" | High |
| FR-LOGIN-06 | The locked out account must be rejected with a locked out error | High |
| FR-LOGIN-07 | The error banner must be dismissible | Medium |
| FR-LOGIN-08 | The login page must show the logo, both fields, the button and the credentials note | Medium |

### 3.2 Product inventory

| ID | Requirement | Priority |
|---|---|---|
| FR-INV-01 | The inventory must list six products with names, prices, descriptions and images | High |
| FR-INV-02 | Adding a product must increase the cart badge by one | High |
| FR-INV-03 | Removing a product must decrease the cart badge by one | High |
| FR-INV-04 | The Add to cart button must change to Remove after adding | Medium |
| FR-INV-05 | The grid must sort by name A to Z, name Z to A, price low to high, and price high to low | High |
| FR-INV-06 | Clicking a product name must open its detail page | Medium |
| FR-INV-07 | The burger menu must open the sidebar with Logout and Reset links | Medium |

### 3.3 Shopping cart

| ID | Requirement | Priority |
|---|---|---|
| FR-CART-01 | The cart must list every added product with its name and price | High |
| FR-CART-02 | Each cart line must show a quantity of 1 | Medium |
| FR-CART-03 | Remove must delete the selected line | High |
| FR-CART-04 | Removing all products must empty the cart and hide the badge | High |
| FR-CART-05 | Continue Shopping must return to the inventory | High |
| FR-CART-06 | Checkout must open the checkout information page | High |

### 3.4 Checkout information

| ID | Requirement | Priority |
|---|---|---|
| FR-CHK-01 | Valid first name, last name and postal code must open the overview | High |
| FR-CHK-02 | An empty first name must show "First Name is required" | High |
| FR-CHK-03 | An empty last name must show "Last Name is required" | High |
| FR-CHK-04 | An empty postal code must show "Postal Code is required" | High |
| FR-CHK-05 | A numeric postal code must be accepted | Medium |
| FR-CHK-06 | Cancel must return to the cart | Medium |
| FR-CHK-07 | The validation banner must be dismissible | Low |

### 3.5 Checkout overview and order

| ID | Requirement | Priority |
|---|---|---|
| FR-OVR-01 | The overview must list the ordered items | High |
| FR-OVR-02 | The item total must equal the sum of the product prices | High |
| FR-OVR-03 | The tax must be 8 percent of the item total | High |
| FR-OVR-04 | The total must equal the item total plus tax | High |
| FR-OVR-05 | The overview must show payment and shipping information | Medium |
| FR-OVR-06 | Finish must open the confirmation page | High |
| FR-OVR-07 | Cancel must return to the inventory | Medium |
| FR-ORD-01 | The confirmation page must thank the user for the order | High |
| FR-ORD-02 | Back Home must return to the inventory | High |
| FR-ORD-03 | The cart must be cleared after a completed order | Medium |

### 3.6 Logout and access control

| ID | Requirement | Priority |
|---|---|---|
| FR-LGT-01 | Logout must return the user to the login page | High |
| FR-LGT-02 | Opening the inventory URL while logged out must be denied with an error | High |

## 4. Non-Functional Requirements

| ID | Requirement |
|---|---|
| NFR-01 | Every interactive element must be located with a stable locator (id, name, CSS selector or XPath) |
| NFR-02 | Every dynamic element must be handled with WebDriverWait, not a fixed sleep |
| NFR-03 | The suite must show a clear pass or fail result for every test and must not stop at the first failure |
| NFR-04 | A failed test must produce a screenshot automatically |
| NFR-05 | The HTML report must be self-contained and open in a browser without other files |
| NFR-06 | The suite must run on Chrome and keep Firefox support behind a configuration switch |
| NFR-07 | The framework must be maintainable: page classes hold locators and actions, tests hold assertions |
| NFR-08 | The suite must support parallel execution without screenshot filename collisions |

## 5. System Interfaces

The framework talks only to the SauceDemo user interface. There is no database, API or
file interface. Report files are written to `reports/` and screenshots to `screenshots/`.

## 6. Acceptance Criteria

1. All six modules have automated coverage, and the suite has at least 50 test cases.
2. Login is tested with valid credentials, invalid data, empty fields and the locked out
   account.
3. Add-to-cart, remove, sorting, cart management and the full checkout are automated.
4. Totals and tax are validated against the catalogue prices.
5. Logout and access control are tested.
6. The HTML report and JUnit XML show the real results of the final run.
7. Every failed test is explained in the defect or summary report.
8. The documentation set in the project guidelines is complete.

## 7. Out of Scope

1. Real payment processing and real shipping.
2. Backend, database or API testing.
3. Mobile layouts other than the desktop viewport.
4. Load, stress and security testing.
5. Changes to the SauceDemo source code or data.
