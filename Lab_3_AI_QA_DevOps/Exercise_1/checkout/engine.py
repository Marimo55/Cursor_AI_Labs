from __future__ import annotations

from dataclasses import dataclass, field
from decimal import Decimal, ROUND_HALF_UP
import re
from typing import Dict, List, Optional, Set


class CheckoutError(Exception):
    pass


class ValidationError(CheckoutError):
    pass


class PaymentError(CheckoutError):
    pass


class DiscountError(CheckoutError):
    pass


@dataclass
class Product:
    sku: str
    name: str
    price: Decimal
    stock: int


@dataclass
class CartItem:
    sku: str
    quantity: int
    unit_price: Decimal


@dataclass
class Coupon:
    code: str
    kind: str  # percent or fixed
    value: Decimal
    min_total: Decimal = Decimal("0")
    active: bool = True
    max_uses: Optional[int] = None
    uses: int = 0
    stackable: bool = False


@dataclass
class EmailMessage:
    to: str
    subject: str
    body: str


@dataclass
class Order:
    order_id: str
    email: str
    items: List[CartItem]
    subtotal: Decimal
    discount: Decimal
    total: Decimal
    status: str


class EmailService:
    def __init__(self) -> None:
        self.sent: List[EmailMessage] = []
        self.fail_sending = False

    def send_order_confirmation(self, email: str, order: Order) -> bool:
        if self.fail_sending:
            return False
        self.sent.append(
            EmailMessage(
                to=email,
                subject=f"Order Confirmed #{order.order_id}",
                body=f"Total: {order.total}",
            )
        )
        return True


class CheckoutService:
    MAX_QTY_PER_ITEM = 10
    SQLI_PATTERN = re.compile(r"('|--|;|/\*|\*/|\bOR\b\s+\d+=\d+)", re.IGNORECASE)

    def __init__(self, catalog: Dict[str, Product], coupons: Dict[str, Coupon], email_service: EmailService):
        self.catalog = catalog
        self.coupons = coupons
        self.email_service = email_service
        self.cart: Dict[str, CartItem] = {}
        self.applied_coupon: Optional[Coupon] = None
        self._processed_request_ids: Set[str] = set()
        self.payment_log: List[Dict[str, str]] = []

    def add_to_cart(self, sku: str, quantity: int = 1) -> None:
        if sku not in self.catalog:
            raise ValidationError("Unknown SKU")
        if quantity <= 0:
            raise ValidationError("Quantity must be positive")

        product = self.catalog[sku]
        existing = self.cart.get(sku)
        new_qty = quantity if not existing else existing.quantity + quantity

        if new_qty > self.MAX_QTY_PER_ITEM:
            raise ValidationError("Quantity exceeds max limit")
        if product.stock < new_qty:
            raise ValidationError("Insufficient stock")

        self.cart[sku] = CartItem(sku=sku, quantity=new_qty, unit_price=product.price)

    def update_quantity(self, sku: str, quantity: int) -> None:
        if sku not in self.cart:
            raise ValidationError("Item not in cart")
        if quantity == 0:
            del self.cart[sku]
            return
        if quantity < 0:
            raise ValidationError("Quantity must be non-negative")
        if quantity > self.MAX_QTY_PER_ITEM:
            raise ValidationError("Quantity exceeds max limit")
        if quantity > self.catalog[sku].stock:
            raise ValidationError("Insufficient stock")
        self.cart[sku].quantity = quantity

    def subtotal(self) -> Decimal:
        total = sum((item.unit_price * item.quantity for item in self.cart.values()), Decimal("0"))
        return total.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    def apply_discount(self, code: str) -> Decimal:
        self._validate_text_input(code)
        if code not in self.coupons:
            raise DiscountError("Invalid code")
        coupon = self.coupons[code]

        if not coupon.active:
            raise DiscountError("Expired or inactive code")
        if coupon.max_uses is not None and coupon.uses >= coupon.max_uses:
            raise DiscountError("Usage limit reached")
        if self.applied_coupon and not coupon.stackable:
            raise DiscountError("Coupon stacking not allowed")

        sub = self.subtotal()
        if sub < coupon.min_total:
            raise DiscountError("Minimum order total not met")

        self.applied_coupon = coupon
        return self._discount_amount(sub)

    def _discount_amount(self, sub: Decimal) -> Decimal:
        if not self.applied_coupon:
            return Decimal("0.00")
        c = self.applied_coupon
        if c.kind == "percent":
            amount = (sub * c.value / Decimal("100"))
        else:
            amount = c.value
        if amount > sub:
            amount = sub
        return amount.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    def total(self) -> Decimal:
        sub = self.subtotal()
        discount = self._discount_amount(sub)
        return (sub - discount).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    def _validate_text_input(self, value: str) -> None:
        if self.SQLI_PATTERN.search(value):
            raise ValidationError("Potentially malicious input")

    def _validate_payment_data(self, card_number: str, exp_month: int, exp_year: int, cvv: str) -> None:
        if not re.fullmatch(r"\d{16}", card_number):
            raise ValidationError("Card number must be 16 digits")
        if not self._passes_luhn(card_number):
            raise ValidationError("Invalid card number")
        if exp_month < 1 or exp_month > 12:
            raise ValidationError("Invalid expiry month")
        if exp_year < 2026:
            raise ValidationError("Card expired")
        if not re.fullmatch(r"\d{3,4}", cvv):
            raise ValidationError("Invalid CVV")

    @staticmethod
    def _passes_luhn(number: str) -> bool:
        digits = [int(d) for d in number]
        checksum = 0
        parity = len(digits) % 2
        for idx, d in enumerate(digits):
            if idx % 2 == parity:
                d = d * 2
                if d > 9:
                    d -= 9
            checksum += d
        return checksum % 10 == 0

    def checkout(
        self,
        email: str,
        address: str,
        card_number: str,
        exp_month: int,
        exp_year: int,
        cvv: str,
        request_id: str,
    ) -> Order:
        self._validate_text_input(email)
        self._validate_text_input(address)

        if not self.cart:
            raise CheckoutError("Cannot checkout with empty cart")
        if request_id in self._processed_request_ids:
            raise CheckoutError("Duplicate checkout request")

        self._validate_payment_data(card_number, exp_month, exp_year, cvv)

        # Re-validate stock right before payment for concurrent purchase protection.
        for sku, item in self.cart.items():
            if item.quantity > self.catalog[sku].stock:
                raise CheckoutError("Stock changed, please update cart")

        # Simulate gateway declines.
        if card_number.endswith("0002"):
            self.payment_log.append({"status": "declined", "reason": "insufficient_funds", "card_last4": card_number[-4:]})
            raise PaymentError("Payment declined")

        for sku, item in self.cart.items():
            self.catalog[sku].stock -= item.quantity

        sub = self.subtotal()
        discount = self._discount_amount(sub)
        total = (sub - discount).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

        order = Order(
            order_id=f"ORD-{len(self._processed_request_ids) + 1:05d}",
            email=email,
            items=list(self.cart.values()),
            subtotal=sub,
            discount=discount,
            total=total,
            status="paid",
        )

        if self.applied_coupon:
            self.applied_coupon.uses += 1

        sent_ok = self.email_service.send_order_confirmation(email, order)
        self.payment_log.append({"status": "paid", "card_last4": card_number[-4:], "email_sent": str(sent_ok).lower()})

        # Sensitive data must never be persisted in logs.
        self._processed_request_ids.add(request_id)
        self.cart = {}
        self.applied_coupon = None
        return order
