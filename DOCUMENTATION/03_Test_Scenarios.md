# Test Scenarios

Each scenario groups the automated test cases that cover one behaviour. The full test
case details, including preconditions, data, steps and status, are in
`04_Test_Cases.md` and `TEST_CASES/Test_Cases.csv`.

## 1. Login and Authentication

| Scenario ID | Scenario | Type | Test cases |
|---|---|---|---|
| TS-LOGIN-01 | Log in with valid credentials | Positive | TC-LOGIN-001 |
| TS-LOGIN-02 | Log in with an unknown username | Negative | TC-LOGIN-002 |
| TS-LOGIN-03 | Log in with a wrong password | Negative | TC-LOGIN-003 |
| TS-LOGIN-04 | Log in with an empty username | Negative | TC-LOGIN-004 |
| TS-LOGIN-05 | Log in with an empty password | Negative | TC-LOGIN-005 |
| TS-LOGIN-06 | Log in with the locked out account | Negative | TC-LOGIN-006 |
| TS-LOGIN-07 | Submit the login form with both fields empty | Negative | TC-LOGIN-007 |
| TS-LOGIN-08 | Check the login page UI and title | UI | TC-LOGIN-008, TC-LOGIN-010, TC-LOGIN-012 |
| TS-LOGIN-09 | Dismiss the authentication error banner | UI | TC-LOGIN-009 |
| TS-LOGIN-10 | Log in with the special accounts | Positive | TC-LOGIN-011, TC-LOGIN-013, TC-LOGIN-014 |

## 2. Product Inventory

| Scenario ID | Scenario | Type | Test cases |
|---|---|---|---|
| TS-INV-01 | Check the inventory page, product count, names and prices | Functional, data | TC-PROD-001 to TC-PROD-004 |
| TS-INV-02 | Add and remove products and watch the cart badge | Functional | TC-PROD-005 to TC-PROD-007, TC-PROD-013 |
| TS-INV-03 | Sort the grid by name and by price in both directions | Functional | TC-PROD-008 to TC-PROD-011 |
| TS-INV-04 | Check that every product shows its own image | UI | TC-PROD-012 |
| TS-INV-05 | Open a product detail page | UI | TC-PROD-014 |
| TS-INV-06 | Open the sidebar menu | UI | TC-PROD-015 |
| TS-INV-07 | Observe the problem_user inventory anomalies | Defect probe | TC-PROD-016 to TC-PROD-018 |
| TS-INV-08 | Observe the problem_user product detail anomaly | Defect probe | TC-PROD-021 |
| TS-INV-09 | Observe the visual_user inventory anomalies (prices and Backpack image) | Defect probe | TC-PROD-019, TC-PROD-020 |

## 3. Shopping Cart

| Scenario ID | Scenario | Type | Test cases |
|---|---|---|---|
| TS-CART-01 | Open an empty cart and check the page UI | Functional, UI | TC-CART-001, TC-CART-011, TC-CART-012 |
| TS-CART-02 | Check cart contents, prices and quantities | Functional, data | TC-CART-002, TC-CART-003, TC-CART-009, TC-CART-010, TC-CART-013 |
| TS-CART-03 | Remove one product and remove all products | Functional | TC-CART-004, TC-CART-005 |
| TS-CART-04 | Continue shopping and keep the badge | Functional | TC-CART-006, TC-CART-008 |
| TS-CART-05 | Proceed from the cart to checkout | Functional | TC-CART-007 |
| TS-CART-06 | Check that error_user can fill the cart | Defect probe | TC-CART-014 |
| TS-CART-07 | Observe the visual_user cart layout anomaly | Defect probe | TC-CART-015 |

## 4. Checkout Information

| Scenario ID | Scenario | Type | Test cases |
|---|---|---|---|
| TS-CHK-01 | Submit valid customer information | Positive | TC-CHK-001, TC-CHK-006, TC-CHK-010 |
| TS-CHK-02 | Submit the form with a missing required field | Negative, boundary | TC-CHK-002 to TC-CHK-005 |
| TS-CHK-03 | Cancel the information page | Functional | TC-CHK-007 |
| TS-CHK-04 | Dismiss the required field error banner | UI | TC-CHK-008 |
| TS-CHK-05 | Check the information page title | UI | TC-CHK-009 |
| TS-CHK-06 | Observe the error_user checkout anomalies | Defect probe | TC-CHK-011, TC-CHK-012 |
| TS-CHK-07 | Observe the problem_user checkout form anomaly | Defect probe | TC-CHK-013 |

## 5. Checkout Overview and Order Completion

| Scenario ID | Scenario | Type | Test cases |
|---|---|---|---|
| TS-OVR-01 | Check the summary, item total, tax and total | Data validation | TC-OVR-001 to TC-OVR-004 |
| TS-OVR-02 | Check payment and shipping information | UI | TC-OVR-007 |
| TS-OVR-03 | Cancel the overview | Functional | TC-OVR-005 |
| TS-OVR-04 | Finish the order | Positive | TC-OVR-006 |
| TS-ORD-01 | Run the full purchase from login to confirmation | End-to-end | TC-ORD-001 |
| TS-ORD-02 | Check the success message | UI | TC-ORD-002 |
| TS-ORD-03 | Go back home after the order | Functional | TC-ORD-003 |
| TS-ORD-04 | Check that the cart is cleared after the order | Functional | TC-ORD-006 |

## 6. Logout and Access Control

| Scenario ID | Scenario | Type | Test cases |
|---|---|---|---|
| TS-LGT-01 | Log out through the sidebar menu | Functional | TC-ORD-004, TC-ORD-007 |
| TS-LGT-02 | Open a protected page after logout | Negative, access control | TC-ORD-005 |

## Summary

| Module | Scenarios | Test cases |
|---|---|---|
| Login | 10 | 14 |
| Inventory | 9 | 21 |
| Cart | 7 | 15 |
| Checkout information | 7 | 13 |
| Overview and order | 8 | 11 |
| Logout | 2 | 3 |
| **Total** | **43** | **77** |
