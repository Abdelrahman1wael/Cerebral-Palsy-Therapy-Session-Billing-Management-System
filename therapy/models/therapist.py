"""Therapist model representing a licensed CP therapy specialist."""

from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models

from config.constants import TherapyType
from therapy.models.base import TimestampedModel


class Therapist(TimestampedModel):
    """Stores therapist credentials, specialty, and billing rate."""

    full_name = models.CharField(max_length=150)
    specialty = models.CharField(
        max_length=20,
        choices=TherapyType.choices,
        default=TherapyType.PHYSICAL,
    )
    license_number = models.CharField(max_length=60, unique=True)
    hourly_rate = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.01"))],
    )
    phone = models.CharField(max_length=30, blank=True)
    email = models.EmailField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["full_name"]

    def __str__(self) -> str:
        return f"{self.full_name} ({self.get_specialty_display()})"
