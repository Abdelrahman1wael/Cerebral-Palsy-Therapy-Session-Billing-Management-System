"""Unit tests for domain models."""

from decimal import Decimal

from django.test import TestCase

from therapy.models import Invoice
from therapy.tests.factories import make_patient, make_session, make_therapist


class ModelBehaviorTests(TestCase):
    """Verify model string representations and computed properties."""

    def test_patient_and_therapist_str(self) -> None:
        patient = make_patient(full_name="Ali Mansour", gmfcs_level="III")
        therapist = make_therapist(full_name="Dr. Sara Noor")
        self.assertIn("Ali Mansour", str(patient))
        self.assertIn("GMFCS III", str(patient))
        self.assertIn("Dr. Sara Noor", str(therapist))

    def test_invoice_balance_due_never_negative(self) -> None:
        patient = make_patient()
        invoice = Invoice.objects.create(
            invoice_number="INV-TEST001",
            patient=patient,
            subtotal=Decimal("100.00"),
            total_amount=Decimal("100.00"),
            amount_paid=Decimal("40.00"),
        )
        self.assertEqual(invoice.balance_due, Decimal("60.00"))

        invoice.amount_paid = Decimal("120.00")
        self.assertEqual(invoice.balance_due, Decimal("0.00"))

    def test_session_str_contains_patient_name(self) -> None:
        session = make_session()
        self.assertIn(session.patient.full_name, str(session))
