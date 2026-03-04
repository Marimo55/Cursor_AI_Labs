from decimal import Decimal
import pytest

from checkout.engine import (
    CheckoutError,
    CheckoutService,
    Coupon,
    DiscountError,
    EmailService,
    PaymentError,
    Product,
    ValidationError,
)


def build_service() -> CheckoutService:
    catalog = {
        "SKU-1": Product("SKU-1", "Laptop", Decimal("1000.00"), 8),
        "SKU-2": Product("SKU-2", "Mouse", Decimal("25.00"), 30),
        "SKU-3": Product("SKU-3", "Cable", Decimal("10.00"), 1),
    }
    coupons = {
        "SAVE10": Coupon("SAVE10", "percent", Decimal("10"), min_total=Decimal("100")),
        "LESS50": Coupon("LESS50", "fixed", Decimal("50"), min_total=Decimal("200")),
        "EXPIRED": Coupon("EXPIRED", "percent", Decimal("5"), active=False),
        "ONCE": Coupon("ONCE", "fixed", Decimal("20"), max_uses=1),
    }
    return CheckoutService(catalog, coupons, EmailService())


def pay(service: CheckoutService, request_id: str = "req-1"):
    return service.checkout(
        email="customer@example.com",
        address="12 Main Street",
        card_number="4242424242424242",
        exp_month=12,
        exp_year=2030,
        cvv="123",
        request_id=request_id,
    )


# Positive: cart behavior

def test_add_single_item_to_cart():
    s = build_service()
    s.add_to_cart("SKU-2", 1)
    assert s.subtotal() == Decimal("25.00")


def test_add_multiple_items_to_cart():
    s = build_service()
    s.add_to_cart("SKU-1", 1)
    s.add_to_cart("SKU-2", 2)
    assert s.subtotal() == Decimal("1050.00")


def test_update_quantity_recalculates_total():
    s = build_service()
    s.add_to_cart("SKU-2", 1)
    s.update_quantity("SKU-2", 4)
    assert s.subtotal() == Decimal("100.00")


def test_remove_item_with_zero_quantity():
    s = build_service()
    s.add_to_cart("SKU-2", 1)
    s.update_quantity("SKU-2", 0)
    assert s.subtotal() == Decimal("0.00")


# Negative: cart

def test_add_unknown_sku_fails():
    s = build_service()
    with pytest.raises(ValidationError):
        s.add_to_cart("SKU-404", 1)


def test_add_out_of_stock_fails():
    s = build_service()
    with pytest.raises(ValidationError):
        s.add_to_cart("SKU-3", 2)


def test_exceed_max_quantity_fails():
    s = build_service()
    with pytest.raises(ValidationError):
        s.add_to_cart("SKU-2", 11)


def test_negative_quantity_fails():
    s = build_service()
    with pytest.raises(ValidationError):
        s.add_to_cart("SKU-2", -1)


# Positive: discounts

def test_apply_valid_percent_discount():
    s = build_service()
    s.add_to_cart("SKU-1", 1)
    discount = s.apply_discount("SAVE10")
    assert discount == Decimal("100.00")
    assert s.total() == Decimal("900.00")


def test_apply_valid_fixed_discount():
    s = build_service()
    s.add_to_cart("SKU-1", 1)
    discount = s.apply_discount("LESS50")
    assert discount == Decimal("50.00")


def test_fixed_discount_cannot_make_total_negative():
    s = build_service()
    s.add_to_cart("SKU-2", 2)
    s.coupons["LESS50"].min_total = Decimal("0")
    discount = s.apply_discount("LESS50")
    assert discount == Decimal("50.00")
    assert s.total() == Decimal("0.00")


# Negative: discounts

def test_invalid_discount_code_fails():
    s = build_service()
    s.add_to_cart("SKU-1", 1)
    with pytest.raises(DiscountError):
        s.apply_discount("NOPE")


def test_expired_discount_code_fails():
    s = build_service()
    s.add_to_cart("SKU-1", 1)
    with pytest.raises(DiscountError):
        s.apply_discount("EXPIRED")


def test_usage_limit_reached_fails():
    s = build_service()
    s.add_to_cart("SKU-1", 1)
    s.apply_discount("ONCE")
    pay(s, request_id="first")

    s.add_to_cart("SKU-1", 1)
    with pytest.raises(DiscountError):
        s.apply_discount("ONCE")


def test_minimum_order_total_not_met_fails():
    s = build_service()
    s.add_to_cart("SKU-2", 1)
    with pytest.raises(DiscountError):
        s.apply_discount("SAVE10")


def test_coupon_stacking_disallowed():
    s = build_service()
    s.add_to_cart("SKU-1", 1)
    s.apply_discount("SAVE10")
    with pytest.raises(DiscountError):
        s.apply_discount("LESS50")


# Positive: payment + order + email

def test_successful_checkout_creates_paid_order_and_email():
    s = build_service()
    s.add_to_cart("SKU-1", 1)
    s.apply_discount("SAVE10")
    order = pay(s)
    assert order.status == "paid"
    assert order.total == Decimal("900.00")
    assert len(s.email_service.sent) == 1


def test_guest_like_checkout_without_discount_success():
    s = build_service()
    s.add_to_cart("SKU-2", 2)
    order = pay(s)
    assert order.total == Decimal("50.00")


def test_order_id_increments_between_orders():
    s = build_service()
    s.add_to_cart("SKU-2", 1)
    first = pay(s, request_id="r1")

    s.add_to_cart("SKU-2", 1)
    second = pay(s, request_id="r2")

    assert first.order_id != second.order_id


def test_email_failure_does_not_block_order():
    s = build_service()
    s.email_service.fail_sending = True
    s.add_to_cart("SKU-2", 1)
    order = pay(s)
    assert order.status == "paid"
    assert len(s.email_service.sent) == 0


# Negative: payment

def test_invalid_card_number_rejected():
    s = build_service()
    s.add_to_cart("SKU-2", 1)
    with pytest.raises(ValidationError):
        s.checkout("customer@example.com", "12 Main Street", "1234", 12, 2030, "123", "req")


def test_luhn_failure_rejected():
    s = build_service()
    s.add_to_cart("SKU-2", 1)
    with pytest.raises(ValidationError):
        s.checkout("customer@example.com", "12 Main Street", "4242424242424241", 12, 2030, "123", "req")


def test_expired_card_rejected():
    s = build_service()
    s.add_to_cart("SKU-2", 1)
    with pytest.raises(ValidationError):
        s.checkout("customer@example.com", "12 Main Street", "4242424242424242", 12, 2025, "123", "req")


def test_invalid_cvv_rejected():
    s = build_service()
    s.add_to_cart("SKU-2", 1)
    with pytest.raises(ValidationError):
        s.checkout("customer@example.com", "12 Main Street", "4242424242424242", 12, 2030, "1a3", "req")


def test_gateway_decline_handled():
    s = build_service()
    s.add_to_cart("SKU-2", 1)
    with pytest.raises(PaymentError):
        s.checkout("customer@example.com", "12 Main Street", "4000000000000002", 12, 2030, "123", "req")


# Edge cases

def test_empty_cart_checkout_fails():
    s = build_service()
    with pytest.raises(CheckoutError):
        pay(s)


def test_duplicate_request_id_prevents_double_charge():
    s = build_service()
    s.add_to_cart("SKU-2", 1)
    pay(s, request_id="dup")

    s.add_to_cart("SKU-2", 1)
    with pytest.raises(CheckoutError):
        pay(s, request_id="dup")


def test_concurrent_stock_change_blocks_checkout():
    s = build_service()
    s.add_to_cart("SKU-3", 1)
    s.catalog["SKU-3"].stock = 0
    with pytest.raises(CheckoutError):
        pay(s)


def test_cart_cleared_after_checkout():
    s = build_service()
    s.add_to_cart("SKU-2", 1)
    pay(s)
    assert s.subtotal() == Decimal("0.00")


def test_price_locked_to_cart_unit_price():
    s = build_service()
    s.add_to_cart("SKU-2", 2)
    s.catalog["SKU-2"].price = Decimal("35.00")
    assert s.subtotal() == Decimal("50.00")


# Security

def test_sql_injection_pattern_in_coupon_rejected():
    s = build_service()
    s.add_to_cart("SKU-1", 1)
    with pytest.raises(ValidationError):
        s.apply_discount("SAVE10' OR 1=1 --")


def test_sql_injection_pattern_in_address_rejected():
    s = build_service()
    s.add_to_cart("SKU-2", 1)
    with pytest.raises(ValidationError):
        s.checkout("customer@example.com", "1 Main'; DROP TABLE users;--", "4242424242424242", 12, 2030, "123", "req")


def test_sql_injection_pattern_in_email_rejected():
    s = build_service()
    s.add_to_cart("SKU-2", 1)
    with pytest.raises(ValidationError):
        s.checkout("a@b.com' OR 1=1 --", "12 Main Street", "4242424242424242", 12, 2030, "123", "req")


def test_pci_no_raw_pan_or_cvv_in_logs():
    s = build_service()
    s.add_to_cart("SKU-2", 1)
    pay(s)
    serialized_logs = str(s.payment_log)
    assert "4242424242424242" not in serialized_logs
    assert "123" not in serialized_logs
    assert "4242" in serialized_logs


@pytest.mark.parametrize(
    "email,address",
    [
        ("good@example.com", "45 Green Ave"),
        ("customer+1@shop.io", "Apartment 12, Building B"),
    ],
)
def test_valid_identity_fields_pass(email, address):
    s = build_service()
    s.add_to_cart("SKU-2", 1)
    order = s.checkout(email, address, "4242424242424242", 12, 2030, "999", f"req-{email}")
    assert order.status == "paid"
