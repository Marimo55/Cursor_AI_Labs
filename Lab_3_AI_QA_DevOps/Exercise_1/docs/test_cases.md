# E-Commerce Checkout Test Cases

## Positive Scenarios
| ID | Category | Scenario | Expected Result |
|---|---|---|---|
| CHK-001 | Cart | Add single in-stock item | Item appears in cart with qty 1 and correct subtotal |
| CHK-002 | Cart | Add multiple SKUs | Combined subtotal reflects all items |
| CHK-003 | Cart | Update quantity | New quantity and totals are updated |
| CHK-004 | Discount | Apply valid percent coupon | Discount amount calculated correctly |
| CHK-005 | Discount | Apply valid fixed coupon | Fixed amount deducted from subtotal |
| CHK-006 | Payment | Successful card payment | Payment authorized and order status is paid |
| CHK-007 | Checkout | End-to-end checkout with discount | Order total reflects discount and stock deducted |
| CHK-008 | Order | Confirmation page/order object | Order ID, totals, and status populated |
| CHK-009 | Email | Confirmation email sent | Email queued/sent with correct order reference |
| CHK-010 | Checkout | Multiple sequential orders | Unique order IDs and consistent state |

## Negative Scenarios
| ID | Category | Scenario | Expected Result |
|---|---|---|---|
| CHK-011 | Cart | Add unknown SKU | Validation error |
| CHK-012 | Cart | Add out-of-stock quantity | Validation error |
| CHK-013 | Cart | Quantity exceeds max per item | Validation error |
| CHK-014 | Cart | Negative quantity | Validation error |
| CHK-015 | Discount | Invalid code | Discount rejected |
| CHK-016 | Discount | Expired/inactive code | Discount rejected |
| CHK-017 | Discount | Usage limit reached | Discount rejected |
| CHK-018 | Discount | Minimum order not met | Discount rejected |
| CHK-019 | Discount | Coupon stacking attempted | Second coupon rejected |
| CHK-020 | Payment | Invalid card format | Validation error |
| CHK-021 | Payment | Luhn failure | Validation error |
| CHK-022 | Payment | Expired card | Validation error |
| CHK-023 | Payment | Invalid CVV | Validation error |
| CHK-024 | Payment | Gateway decline/insufficient funds | Payment error, order not created |
| CHK-025 | Email | Email provider failure | Order still paid, email failure handled gracefully |

## Edge Cases
| ID | Category | Scenario | Expected Result |
|---|---|---|---|
| CHK-026 | Checkout | Empty cart checkout | Checkout blocked |
| CHK-027 | Payment | Duplicate request submission | Second request blocked (idempotency) |
| CHK-028 | Stock | Concurrent stock reduction before pay | Checkout blocked and user asked to refresh cart |
| CHK-029 | Post-checkout | Cart state after success | Cart cleared |
| CHK-030 | Pricing | Catalog price changes after add | Cart keeps original unit price |
| CHK-031 | Discount | Fixed discount higher than subtotal | Total floors at 0.00 |
| CHK-032 | Input | Valid identity/address formats | Checkout succeeds for normal text variants |

## Security Scenarios
| ID | Category | Scenario | Expected Result |
|---|---|---|---|
| CHK-033 | Input Validation | SQL injection in coupon field | Request rejected |
| CHK-034 | Input Validation | SQL injection in shipping address | Request rejected |
| CHK-035 | Input Validation | SQL injection in email field | Request rejected |
| CHK-036 | PCI | PAN/CVV in logs | Raw PAN/CVV never logged; only masked/last4 |
| CHK-037 | Payment Data | Strict numeric card validation | Non-numeric or malformed values rejected |
| CHK-038 | API Hardening | Replay attempt using same request ID | Duplicate order prevented |

Total: 38 test cases across positive, negative, edge, and security categories.
