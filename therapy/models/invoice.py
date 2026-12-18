"""Invoice model for billing one or more completed therapy sessions."""

from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models

from config.constants import InvoiceStatus
from therapy.models.base import TimestampedModel
from therapy.models.patient import Patient
from therapy.models.session import TherapySession


class Invoice(TimestampedModel):
    """Represents a patient billing statement covering therapy sessions."""

    invoice_number = models.CharField(max_length=40, unique=True)
    patient = models.ForeignKey(
        Patient,
        on_delete=models.PROTECT,
        related_name="invoices",
    )
    sessions = models.ManyToManyField(
        TherapySession,
        related_name="invoices",
        blank=True,
    )
    subtotal = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    discount_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    tax_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    total_amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    amount_paid = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        default=Decimal("0.00"),
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    status = models.CharField(
        max_length=15,
        choices=InvoiceStatus.choices,
        default=InvoiceStatus.ISSUED,
    )
    due_date = models.DateField(null=True, blank=True)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-created_at"]

    @property
    def balance_due(self) -> Decimal:
        """Return remaining unpaid amount on this invoice."""
        remaining = self.total_amount - self.amount_paid
        return max(remaining, Decimal("0.00"))

    def __str__(self) -> str:
        return f"{self.invoice_number} - {self.patient.full_name} ({self.status})"
