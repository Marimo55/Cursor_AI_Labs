# E-Commerce Checkout QA Project (pytest)

This project delivers comprehensive checkout test coverage for:
- Add to cart
- Discount code handling
- Payment processing
- Order confirmation
- Email notifications
- Security checks (payment data validation, SQL injection prevention, PCI-safe logging)

## Structure
- `checkout/engine.py`: lightweight checkout domain logic used by tests.
- `tests/test_checkout.py`: 30+ executable automated tests.
- `docs/test_cases.md`: full manual test-case catalog (38 cases).
- `docs/test_data_strategy.md`: test data generation strategy.

## Run
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
pytest -v
```

## Coverage Mapping
- Positive flow: successful cart-to-order journey including discount and email.
- Negative flow: invalid coupons, payment failures, validation failures.
- Edge cases: empty cart, max quantity, duplicate requests, concurrent stock changes.
- Security: SQL injection rejection, strict payment format checks, PAN/CVV log protection.

## Acceptance Criteria Traceability
- All critical checkout paths covered: Yes (cart, discount, payment, order, email).
- Payment security validated: Yes (Luhn, format checks, CVV, masked logging).
- Error handling tested: Yes (coupon, payment, stock, empty cart, duplicate request).
- Test scripts executable and passing: Provided as pytest suite; run command above.
