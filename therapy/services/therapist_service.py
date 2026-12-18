"""Business logic for managing therapists and their billing rates."""

from decimal import Decimal, InvalidOperation
from typing import Any

from django.db.models import QuerySet

from config.constants import TherapyType
from therapy.models import Therapist
from therapy.services.exceptions import ConflictError, NotFoundError, ValidationError


def list_therapists(*, active_only: bool = True, specialty: str = "") -> QuerySet[Therapist]:
    """Return therapists optionally filtered by active flag and specialty."""
    qs = Therapist.objects.all()
    if active_only:
        qs = qs.filter(is_active=True)
    if specialty:
        qs = qs.filter(specialty=specialty)
    return qs


def get_therapist(therapist_id: int) -> Therapist:
    """Fetch a therapist by ID or raise NotFoundError."""
    therapist = Therapist.objects.filter(pk=therapist_id).first()
    if therapist is None:
        raise NotFoundError(f"Therapist {therapist_id} not found.")
    return therapist


def create_therapist(data: dict[str, Any]) -> Therapist:
    """Validate and register a new therapist."""
    full_name = (data.get("full_name") or "").strip()
    license_number = (data.get("license_number") or "").strip()
    specialty = data.get("specialty", TherapyType.PHYSICAL)

    if not full_name or not license_number:
        raise ValidationError("full_name and license_number are required.")
    if specialty not in TherapyType.values:
        raise ValidationError(f"Invalid specialty '{specialty}'.")
    if Therapist.objects.filter(license_number=license_number).exists():
        raise ConflictError(f"License number '{license_number}' is already registered.")

    hourly_rate = _parse_positive_decimal(data.get("hourly_rate"), "hourly_rate")

    return Therapist.objects.create(
        full_name=full_name,
        specialty=specialty,
        license_number=license_number,
        hourly_rate=hourly_rate,
        phone=(data.get("phone") or "").strip(),
        email=(data.get("email") or "").strip(),
    )


def update_therapist(therapist_id: int, data: dict[str, Any]) -> Therapist:
    """Update allowed fields on an existing therapist."""
    therapist = get_therapist(therapist_id)

    if "specialty" in data and data["specialty"] not in TherapyType.values:
        raise ValidationError(f"Invalid specialty '{data['specialty']}'.")
    if "hourly_rate" in data:
        therapist.hourly_rate = _parse_positive_decimal(data["hourly_rate"], "hourly_rate")

    for field in ("full_name", "specialty", "phone", "email", "is_active"):
        if field in data:
            setattr(therapist, field, data[field])

    therapist.save()
    return therapist


def _parse_positive_decimal(raw: Any, field_name: str) -> Decimal:
    """Convert raw input to a strictly positive Decimal."""
    if raw is None or raw == "":
        raise ValidationError(f"{field_name} is required.")
    try:
        value = Decimal(str(raw))
    except (InvalidOperation, ValueError) as exc:
        raise ValidationError(f"Invalid decimal for {field_name}.") from exc
    if value <= Decimal("0.00"):
        raise ValidationError(f"{field_name} must be greater than zero.")
    return value.quantize(Decimal("0.01"))
