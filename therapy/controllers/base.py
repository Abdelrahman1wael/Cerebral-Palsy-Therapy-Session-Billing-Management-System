"""Shared controller helpers for JSON parsing, responses, and serialization."""

import json
from typing import Any

from django.http import HttpRequest, JsonResponse

from therapy.models import Invoice, Patient, Payment, Therapist, TherapySession
from therapy.services.exceptions import ValidationError


def parse_json_body(request: HttpRequest) -> dict[str, Any]:
    """Decode JSON request body into a dictionary."""
    if not request.body:
        return {}
    try:
        payload = json.loads(request.body.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValidationError("Request body must be valid JSON.") from exc
    if not isinstance(payload, dict):
        raise ValidationError("JSON body must be an object.")
    return payload


def ok(data: Any, status: int = 200) -> JsonResponse:
    """Return a standard JSON success response."""
    return JsonResponse({"data": data}, status=status)


def method_not_allowed(allowed: list[str]) -> JsonResponse:
    """Return a 405 JSON response."""
    response = JsonResponse(
        {"error": "method_not_allowed", "message": f"Allowed methods: {', '.join(allowed)}"},
        status=405,
    )
    response["Allow"] = ", ".join(allowed)
    return response


def serialize_patient(patient: Patient) -> dict[str, Any]:
    """Convert a Patient model instance into a JSON-serializable dict."""
    return {
        "id": patient.pk,
        "full_name": patient.full_name,
        "date_of_birth": patient.date_of_birth.isoformat(),
        "gmfcs_level": patient.gmfcs_level,
        "guardian_name": patient.guardian_name,
        "guardian_phone": patient.guardian_phone,
        "guardian_email": patient.guardian_email,
        "insurance_provider": patient.insurance_provider,
        "insurance_policy_number": patient.insurance_policy_number,
        "is_active": patient.is_active,
    }


def serialize_therapist(therapist: Therapist) -> dict[str, Any]:
    """Convert a Therapist model instance into a JSON-serializable dict."""
    return {
        "id": therapist.pk,
        "full_name": therapist.full_name,
        "specialty": therapist.specialty,
        "license_number": therapist.license_number,
        "hourly_rate": str(therapist.hourly_rate),
        "phone": therapist.phone,
        "email": therapist.email,
        "is_active": therapist.is_active,
    }


def serialize_session(session: TherapySession) -> dict[str, Any]:
    """Convert a TherapySession model instance into a JSON-serializable dict."""
    return {
        "id": session.pk,
        "patient_id": session.patient_id,
        "patient_name": session.patient.full_name,
        "therapist_id": session.therapist_id,
        "therapist_name": session.therapist.full_name,
        "therapy_type": session.therapy_type,
        "scheduled_at": session.scheduled_at.isoformat(),
        "duration_minutes": session.duration_minutes,
        "status": session.status,
        "session_fee": str(session.session_fee),
        "clinical_notes": session.clinical_notes,
    }


def serialize_payment(payment: Payment) -> dict[str, Any]:
    """Convert a Payment model instance into a JSON-serializable dict."""
    return {
        "id": payment.pk,
        "invoice_id": payment.invoice_id,
        "amount": str(payment.amount),
        "method": payment.method,
        "reference_number": payment.reference_number,
        "paid_at": payment.paid_at.isoformat(),
    }


def serialize_invoice(invoice: Invoice) -> dict[str, Any]:
    """Convert an Invoice model instance into a JSON-serializable dict."""
    return {
        "id": invoice.pk,
        "invoice_number": invoice.invoice_number,
        "patient_id": invoice.patient_id,
        "patient_name": invoice.patient.full_name,
        "session_ids": [s.pk for s in invoice.sessions.all()],
        "subtotal": str(invoice.subtotal),
        "discount_amount": str(invoice.discount_amount),
        "tax_amount": str(invoice.tax_amount),
        "total_amount": str(invoice.total_amount),
        "amount_paid": str(invoice.amount_paid),
        "balance_due": str(invoice.balance_due),
        "status": invoice.status,
        "payments": [serialize_payment(p) for p in invoice.payments.all()],
    }
