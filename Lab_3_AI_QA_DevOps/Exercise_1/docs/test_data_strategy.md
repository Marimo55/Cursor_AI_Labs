# Test Data Generation Strategy

## Goals
- Produce deterministic and repeatable checkout test data.
- Cover realistic combinations without brittle random behavior.
- Ensure security-sensitive payloads are explicit and auditable.

## Data Domains
- Products: SKU, unit price, stock level, max qty boundaries.
- Coupons: valid/invalid/expired/usage-limited, min-total and stacking rules.
- Payment cards: valid Luhn card, invalid Luhn card, declined card suffix.
- Customer identity: valid emails/addresses and malicious strings for SQL injection checks.

## Generation Approach
- Base fixtures are deterministic factory functions in tests.
- Parameterized tests expand valid identity/address combinations.
- Security payload sets are fixed strings (e.g., `' OR 1=1 --`, `DROP TABLE`) for repeatable assertions.
- Edge data includes boundary values:
  - Quantity: 0, 1, max (10), max+1 (11)
  - Stock: exact match, insufficient, and post-cart stock change
  - Discount math: percentage, fixed, and fixed > subtotal

## Data Isolation
- Each test creates a fresh service fixture (`build_service`) to avoid state leakage.
- Coupon usage and stock modifications are local to each test instance.

## Scaling Plan
- Move factories to `tests/factories.py` when suite grows.
- Add property-based tests (Hypothesis) for card field constraints and total invariants.
- Add environment-specific datasets for sandbox vs production-like payment gateways.
