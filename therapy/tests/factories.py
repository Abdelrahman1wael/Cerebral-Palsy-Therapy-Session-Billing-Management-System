"""Reusable test data factories for therapy models."""

from datetime import date, datetime, timedelta, timezone as dt_timezone
from decimal import Decimal
import uuid

from config.constants import GMFCSLevel, SessionStatus, TherapyType
from therapy.models import Patient, Therapist, TherapySession


def make_patient(**overrides) -> Patient:
    """Create and persist a Patient with sensible defaults."""
    defaults = {
        "full_name": "Layla Hassan",
        "date_of_birth": date(2018, 5, 14),
        "gmfcs_level": GMFCSLevel.LEVEL_II,
        "guardian_name": "Nadia Hassan",
        "guardian_phone": "+1-555-0101",
    }
    defaults.update(overrides)
    return Patient.objects.create(**defaults)


def make_therapist(**overrides) -> Therapist:
    """Create and persist a Therapist with a unique license number."""
    defaults = {
        "full_name": "Dr. Omar Karim",
        "specialty": TherapyType.PHYSICAL,
        "license_number": f"PT-{uuid.uuid4().hex[:6].upper()}",
        "hourly_rate": Decimal("120.00"),
    }
    defaults.update(overrides)
    return Therapist.objects.create(**defaults)


def make_session(patient: Patient | None = None, therapist: Therapist | None = None, **overrides) -> TherapySession:
    """Create and persist a TherapySession with sensible defaults."""
    patient = patient or make_patient()
    therapist = therapist or make_therapist()
    defaults = {
        "patient": patient,
        "therapist": therapist,
        "therapy_type": therapist.specialty,
        "scheduled_at": datetime.now(dt_timezone.utc) + timedelta(days=1),
        "duration_minutes": 60,
        "status": SessionStatus.SCHEDULED,
        "session_fee": therapist.hourly_rate,
    }
    defaults.update(overrides)
    return TherapySession.objects.create(**defaults)
