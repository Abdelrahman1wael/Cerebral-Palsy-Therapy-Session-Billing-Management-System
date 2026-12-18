"""Payment model recording transactions applied to an invoice."""

from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone

from config.constants import PaymentMethod
from therapy.models.base import TimestampedModel
from therapy.models.invoice import Invoice


class Payment(TimestampedModel):
    """Represents a single payment received against an invoice."""

    invoice = models.ForeignKey(
        Invoice,
        on_delete=models.PROTECT,
        related_name="payments",
    )
    amount = models.DecimalField(
        max_digits=10,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    method = models.CharField(
        max_length=20,
        choices=PaymentMethod.choices,
        default=PaymentMethod.CARD,
    )
    reference_number = models.CharField(max_length=80, blank=True)
    paid_at = models.DateTimeField(default=timezone.now)
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-paid_at"]

    def __str__(self) -> str:
        return f"Payment {self.amount} via {self.method} for {self.invoice.invoice_number}"
