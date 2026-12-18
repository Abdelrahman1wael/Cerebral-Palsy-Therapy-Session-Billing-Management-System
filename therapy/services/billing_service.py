"""Business logic for invoicing completed sessions and recording payments."""

from decimal import Decimal
import uuid
from typing import Any

from django.db import transaction
from django.db.models import QuerySet

from config.constants import InvoiceStatus, PaymentMethod, SessionStatus
from therapy.models import Invoice, Payment, TherapySession
from therapy.services.exceptions import ConflictError, NotFoundError, ValidationError
from therapy.services.patient_service import get_patient


def list_invoices(*, patient_id: int | None = None, status: str = "") -> QuerySet[Invoice]:
    """Return invoices with optional patient and status filters."""
    qs = Invoice.objects.select_related("patient").prefetch_related("sessions", "payments")
    if patient_id is not None:
        qs = qs.filter(patient_id=patient_id)
    if status:
        qs = qs.filter(status=status)
    return qs


def get_invoice(invoice_id: int) -> Invoice:
    """Fetch a single invoice or raise NotFoundError."""
    invoice = (
        Invoice.objects.select_related("patient")
        .prefetch_related("sessions", "payments")
        .filter(pk=invoice_id)
        .first()
    )
    if invoice is None:
        raise NotFoundError(f"Invoice {invoice_id} not found.")
    return invoice


@transaction.atomic
def create_invoice(data: dict[str, Any]) -> Invoice:
    """Generate an invoice for one or more completed sessions of a patient."""
    patient_id = data.get("patient_id")
    session_ids = data.get("session_ids") or []
    if not patient_id or not session_ids:
        raise ValidationError("patient_id and a non-empty list of session_ids are required.")

    patient = get_patient(int(patient_id))
    sessions = list(TherapySession.objects.filter(pk__in=session_ids))
    if len(sessions) != len(set(session_ids)):
        raise NotFoundError("One or more requested sessions do not exist.")

    for session in sessions:
        if session.patient_id != patient.pk:
            raise ValidationError(f"Session {session.pk} does not belong to patient {patient.pk}.")
        if session.status != SessionStatus.COMPLETED:
            raise ConflictError(f"Session {session.pk} must be completed before billing.")

    subtotal = sum((s.session_fee for s in sessions), Decimal("0.00"))
    discount = _to_non_negative_decimal(data.get("discount_amount", "0.00"), "discount_amount")
    tax = _to_non_negative_decimal(data.get("tax_amount", "0.00"), "tax_amount")

    if discount > subtotal:
        raise ValidationError("discount_amount cannot exceed subtotal.")

    total = (subtotal - discount + tax).quantize(Decimal("0.01"))

    invoice = Invoice.objects.create(
        invoice_number=_generate_invoice_number(),
        patient=patient,
        subtotal=subtotal,
        discount_amount=discount,
        tax_amount=tax,
        total_amount=total,
        status=InvoiceStatus.PAID if total == Decimal("0.00") else InvoiceStatus.ISSUED,
        notes=(data.get("notes") or "").strip(),
    )
    invoice.sessions.set(sessions)
    return invoice


@transaction.atomic
def record_payment(invoice_id: int, data: dict[str, Any]) -> Payment:
    """Apply a payment to an invoice and update its paid status."""
    invoice = get_invoice(invoice_id)
    if invoice.status in {InvoiceStatus.PAID, InvoiceStatus.VOID}:
        raise ConflictError(f"Cannot record payment on an invoice with status '{invoice.status}'.")

    amount = _to_non_negative_decimal(data.get("amount"), "amount", allow_zero=False)
    if amount > invoice.balance_due:
        raise ValidationError(
            f"Payment amount {amount} exceeds remaining balance {invoice.balance_due}."
        )

    method = data.get("method", PaymentMethod.CARD)
    if method not in PaymentMethod.values:
        raise ValidationError(f"Invalid payment method '{method}'.")

    payment = Payment.objects.create(
        invoice=invoice,
        amount=amount,
        method=method,
        reference_number=(data.get("reference_number") or "").strip(),
        notes=(data.get("notes") or "").strip(),
    )

    invoice.amount_paid = (invoice.amount_paid + amount).quantize(Decimal("0.01"))
    invoice.status = (
        InvoiceStatus.PAID
        if invoice.amount_paid >= invoice.total_amount
        else InvoiceStatus.PARTIAL
    )
    invoice.save()
    return payment


def _generate_invoice_number() -> str:
    """Return a short unique invoice identifier."""
    return f"INV-{uuid.uuid4().hex[:8].upper()}"


def _to_non_negative_decimal(raw: Any, field_name: str, *, allow_zero: bool = True) -> Decimal:
    """Validate and convert raw value into a quantized Decimal."""
    if raw is None or raw == "":
        raise ValidationError(f"{field_name} is required.")
    value = Decimal(str(raw)).quantize(Decimal("0.01"))
    if value < Decimal("0.00") or (not allow_zero and value == Decimal("0.00")):
        comparator = "non-negative" if allow_zero else "greater than zero"
        raise ValidationError(f"{field_name} must be {comparator}.")
    return value
