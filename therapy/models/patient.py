"""Patient model representing a Cerebral Palsy therapy client."""

from django.db import models

from config.constants import GMFCSLevel
from therapy.models.base import TimestampedModel


class Patient(TimestampedModel):
    """Stores patient demographics, guardian contact, and CP classification."""

    full_name = models.CharField(max_length=150)
    date_of_birth = models.DateField()
    gmfcs_level = models.CharField(
        max_length=4,
        choices=GMFCSLevel.choices,
        default=GMFCSLevel.LEVEL_II,
    )
    guardian_name = models.CharField(max_length=150)
    guardian_phone = models.CharField(max_length=30)
    guardian_email = models.EmailField(blank=True)
    insurance_provider = models.CharField(max_length=120, blank=True)
    insurance_policy_number = models.CharField(max_length=80, blank=True)
    medical_notes = models.TextField(blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["full_name"]

    def __str__(self) -> str:
        return f"{self.full_name} (GMFCS {self.gmfcs_level})"
