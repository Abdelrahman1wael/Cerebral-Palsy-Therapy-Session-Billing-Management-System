"""Business logic for scheduling and managing therapy sessions."""

from datetime import datetime, timedelta
from decimal import Decimal
from typing import Any

from django.db.models import QuerySet
from django.utils import timezone

from config.constants import SessionStatus, TherapyType
from therapy.models import TherapySession
from therapy.services.exceptions import ConflictError, NotFoundError, ValidationError
from therapy.services.patient_service import get_patient
from therapy.services.therapist_service import get_therapist


def list_sessions(
    *,
    patient_id: int | None = None,
    therapist_id: int | None = None,
    status: str = "",
) -> QuerySet[TherapySession]:
    """Return sessions with optional patient, therapist, and status filters."""
    qs = TherapySession.objects.select_related("patient", "therapist")
    if patient_id is not None:
        qs = qs.filter(patient_id=patient_id)
    if therapist_id is not None:
        qs = qs.filter(therapist_id=therapist_id)
    if status:
        qs = qs.filter(status=status)
    return qs


def get_session(session_id: int) -> TherapySession:
    """Fetch a single therapy session or raise NotFoundError."""
    session = TherapySession.objects.select_related("patient", "therapist").filter(pk=session_id).first()
    if session is None:
        raise NotFoundError(f"TherapySession {session_id} not found.")
    return session


def schedule_session(data: dict[str, Any]) -> TherapySession:
    """Schedule a therapy session after verifying entities and therapist availability."""
    patient = get_patient(_require_int(data.get("patient_id"), "patient_id"))
    therapist = get_therapist(_require_int(data.get("therapist_id"), "therapist_id"))

    if not patient.is_active:
        raise ValidationError("Cannot schedule a session for an inactive patient.")
    if not therapist.is_active:
        raise ValidationError("Cannot schedule a session with an inactive therapist.")

    scheduled_at = _parse_datetime(data.get("scheduled_at"))
    duration = int(data.get("duration_minutes", 60))
    if duration < 15:
        raise ValidationError("duration_minutes must be at least 15.")

    therapy_type = data.get("therapy_type", therapist.specialty)
    if therapy_type not in TherapyType.values:
        raise ValidationError(f"Invalid therapy_type '{therapy_type}'.")

    _ensure_no_therapist_overlap(therapist.pk, scheduled_at, duration)

    fee = _calculate_session_fee(therapist.hourly_rate, duration, data.get("session_fee"))

    return TherapySession.objects.create(
        patient=patient,
        therapist=therapist,
        therapy_type=therapy_type,
        scheduled_at=scheduled_at,
        duration_minutes=duration,
        session_fee=fee,
        clinical_notes=(data.get("clinical_notes") or "").strip(),
    )


def complete_session(session_id: int, clinical_notes: str = "") -> TherapySession:
    """Mark a scheduled session as completed."""
    session = get_session(session_id)
    if session.status != SessionStatus.SCHEDULED:
        raise ConflictError(f"Only scheduled sessions can be completed (current: {session.status}).")

    session.status = SessionStatus.COMPLETED
    if clinical_notes:
        session.clinical_notes = clinical_notes.strip()
    session.save()
    return session


def cancel_session(session_id: int, reason: str = "") -> TherapySession:
    """Cancel a scheduled session."""
    session = get_session(session_id)
    if session.status != SessionStatus.SCHEDULED:
        raise ConflictError(f"Only scheduled sessions can be cancelled (current: {session.status}).")

    session.status = SessionStatus.CANCELLED
    if reason:
        prefix = f"{session.clinical_notes}\n" if session.clinical_notes else ""
        session.clinical_notes = f"{prefix}Cancelled: {reason.strip()}"
    session.save()
    return session


def _ensure_no_therapist_overlap(therapist_id: int, start: datetime, duration_minutes: int) -> None:
    """Raise ConflictError if the therapist has an overlapping active session."""
    end = start + timedelta(minutes=duration_minutes)
    existing = TherapySession.objects.filter(
        therapist_id=therapist_id,
        status=SessionStatus.SCHEDULED,
    )
    for other in existing:
        other_end = other.scheduled_at + timedelta(minutes=other.duration_minutes)
        if start < other_end and end > other.scheduled_at:
            raise ConflictError("Therapist already has a scheduled session in this time slot.")


def _calculate_session_fee(hourly_rate: Decimal, duration_minutes: int, override: Any) -> Decimal:
    """Compute session fee from therapist hourly rate unless explicitly overridden."""
    if override is not None:
        return Decimal(str(override)).quantize(Decimal("0.01"))
    prorated = hourly_rate * (Decimal(duration_minutes) / Decimal(60))
    return prorated.quantize(Decimal("0.01"))


def _require_int(value: Any, field_name: str) -> int:
    """Validate and cast a required integer identifier."""
    if value is None:
        raise ValidationError(f"{field_name} is required.")
    try:
        return int(value)
    except (TypeError, ValueError) as exc:
        raise ValidationError(f"{field_name} must be an integer.") from exc


def _parse_datetime(raw: Any) -> datetime:
    """Parse an ISO-8601 datetime and ensure it is timezone-aware."""
    if isinstance(raw, datetime):
        dt = raw
    elif isinstance(raw, str) and raw.strip():
        try:
            dt = datetime.fromisoformat(raw.strip())
        except ValueError as exc:
            raise ValidationError("Invalid ISO-8601 datetime for scheduled_at.") from exc
    else:
        raise ValidationError("scheduled_at is required.")

    if timezone.is_naive(dt):
        dt = timezone.make_aware(dt, timezone.get_current_timezone())
    return dt
