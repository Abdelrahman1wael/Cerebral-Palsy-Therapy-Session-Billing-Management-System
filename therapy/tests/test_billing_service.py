"""Unit tests for billing_service invoicing and payments."""

from decimal import Decimal

from django.test import TestCase

from config.constants import InvoiceStatus, PaymentMethod, SessionStatus
from therapy.services import billing_service
from therapy.services.exceptions import ConflictError, ValidationError
from therapy.tests.factories import make_patient, make_session, make_therapist


class BillingServiceTests(TestCase):
    """Verify invoice generation, totals calculation, and payment tracking."""

    def test_create_invoice_and_partial_then_full_payment(self) -> None:
        patient = make_patient()
        therapist = make_therapist(hourly_rate=Decimal("100.00"))
        s1 = make_session(
            patient=patient,
            therapist=therapist,
            status=SessionStatus.COMPLETED,
            session_fee=Decimal("100.00"),
        )
        s2 = make_session(
            patient=patient,
            therapist=therapist,
            status=SessionStatus.COMPLETED,
            session_fee=Decimal("100.00"),
        )

        invoice = billing_service.create_invoice(
            {
                "patient_id": patient.pk,
                "session_ids": [s1.pk, s2.pk],
                "discount_amount": "20.00",
                "tax_amount": "10.00",
            }
        )
        self.assertEqual(invoice.subtotal, Decimal("200.00"))
        self.assertEqual(invoice.total_amount, Decimal("190.00"))
        self.assertEqual(invoice.status, InvoiceStatus.ISSUED)

        billing_service.record_payment(
            invoice.pk,
            {"amount": "90.00", "method": PaymentMethod.CASH},
        )
        invoice.refresh_from_db()
        self.assertEqual(invoice.status, InvoiceStatus.PARTIAL)
        self.assertEqual(invoice.balance_due, Decimal("100.00"))

        billing_service.record_payment(
            invoice.pk,
            {"amount": "100.00", "method": PaymentMethod.CARD},
        )
        invoice.refresh_from_db()
        self.assertEqual(invoice.status, InvoiceStatus.PAID)
        self.assertEqual(invoice.balance_due, Decimal("0.00"))

    def test_cannot_bill_scheduled_session(self) -> None:
        session = make_session(status=SessionStatus.SCHEDULED)
        with self.assertRaises(ConflictError):
            billing_service.create_invoice(
                {"patient_id": session.patient_id, "session_ids": [session.pk]}
            )

    def test_overpayment_raises_validation_error(self) -> None:
        session = make_session(status=SessionStatus.COMPLETED, session_fee=Decimal("50.00"))
        invoice = billing_service.create_invoice(
            {"patient_id": session.patient_id, "session_ids": [session.pk]}
        )
        with self.assertRaises(ValidationError):
            billing_service.record_payment(invoice.pk, {"amount": "75.00"})
