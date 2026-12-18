"""TherapySession model tracking scheduled and completed CP sessions."""

from decimal import Decimal

from django.core.validators import MinValueValidator
from django.db import models

from config.constants import SessionStatus, TherapyType
from therapy.models.base import TimestampedModel
from therapy.models.patient import Patient
from therapy.models.therapist import Therapist


class TherapySession(TimestampedModel):
    """Represents a single therapy appointment between a patient and therapist."""

    patient = models.ForeignKey(
        Patient,
        on_delete=models.PROTECT,
        related_name="sessions",
    )
    therapist = models.ForeignKey(
        Therapist,
        on_delete=models.PROTECT,
        related_name="sessions",
    )
    therapy_type = models.CharField(
        max_length=20,
        choices=TherapyType.choices,
        default=TherapyType.PHYSICAL,
    )
    scheduled_at = models.DateTimeField()
    duration_minutes = models.PositiveIntegerField(
        default=60,
        validators=[MinValueValidator(15)],
    )
    status = models.CharField(
        max_length=15,
        choices=SessionStatus.choices,
        default=SessionStatus.SCHEDULED,
    )
    session_fee = models.DecimalField(
        max_digits=8,
        decimal_places=2,
        validators=[MinValueValidator(Decimal("0.00"))],
    )
    clinical_notes = models.TextField(blank=True)

    class Meta:
        ordering = ["-scheduled_at"]

    def __str__(self) -> str:
        return f"Session #{self.pk}: {self.patient.full_name} @ {self.scheduled_at:%Y-%m-%d %H:%M}"
