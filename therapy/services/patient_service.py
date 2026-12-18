"""Business logic for managing Cerebral Palsy patients."""

from datetime import date
from typing import Any

from django.db.models import QuerySet

from config.constants import GMFCSLevel
from therapy.models import Patient
from therapy.services.exceptions import NotFoundError, ValidationError


def list_patients(*, active_only: bool = True, search: str = "") -> QuerySet[Patient]:
    """Return patients optionally filtered by active status and name search."""
    qs = Patient.objects.all()
    if active_only:
        qs = qs.filter(is_active=True)
    if search:
        qs = qs.filter(full_name__icontains=search.strip())
    return qs


def get_patient(patient_id: int) -> Patient:
    """Fetch a single patient or raise NotFoundError."""
    patient = Patient.objects.filter(pk=patient_id).first()
    if patient is None:
        raise NotFoundError(f"Patient {patient_id} not found.")
    return patient


def create_patient(data: dict[str, Any]) -> Patient:
    """Validate and create a new patient record."""
    full_name = (data.get("full_name") or "").strip()
    guardian_name = (data.get("guardian_name") or "").strip()
    guardian_phone = (data.get("guardian_phone") or "").strip()
    dob_raw = data.get("date_of_birth")

    if not full_name or not guardian_name or not guardian_phone or not dob_raw:
        raise ValidationError(
            "full_name, date_of_birth, guardian_name, and guardian_phone are required."
        )

    dob = dob_raw if isinstance(dob_raw, date) else _parse_date(str(dob_raw))
    gmfcs_level = data.get("gmfcs_level", GMFCSLevel.LEVEL_II)
    if gmfcs_level not in GMFCSLevel.values:
        raise ValidationError(f"Invalid gmfcs_level '{gmfcs_level}'.")

    return Patient.objects.create(
        full_name=full_name,
        date_of_birth=dob,
        gmfcs_level=gmfcs_level,
        guardian_name=guardian_name,
        guardian_phone=guardian_phone,
        guardian_email=(data.get("guardian_email") or "").strip(),
        insurance_provider=(data.get("insurance_provider") or "").strip(),
        insurance_policy_number=(data.get("insurance_policy_number") or "").strip(),
        medical_notes=(data.get("medical_notes") or "").strip(),
    )


def update_patient(patient_id: int, data: dict[str, Any]) -> Patient:
    """Update allowed fields on an existing patient."""
    patient = get_patient(patient_id)
    updatable_fields = {
        "full_name",
        "gmfcs_level",
        "guardian_name",
        "guardian_phone",
        "guardian_email",
        "insurance_provider",
        "insurance_policy_number",
        "medical_notes",
        "is_active",
    }

    if "gmfcs_level" in data and data["gmfcs_level"] not in GMFCSLevel.values:
        raise ValidationError(f"Invalid gmfcs_level '{data['gmfcs_level']}'.")

    for field in updatable_fields:
        if field in data:
            setattr(patient, field, data[field])

    patient.save()
    return patient


def _parse_date(value: str) -> date:
    """Parse an ISO YYYY-MM-DD date string."""
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise ValidationError(f"Invalid date format '{value}'; expected YYYY-MM-DD.") from exc
