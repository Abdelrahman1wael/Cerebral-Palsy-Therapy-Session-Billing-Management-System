"""HTTP controllers for therapy session scheduling and lifecycle."""

from django.http import HttpRequest, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from therapy.controllers.base import method_not_allowed, ok, parse_json_body, serialize_session
from therapy.services import session_service


@csrf_exempt
def session_collection(request: HttpRequest) -> JsonResponse:
    """Handle GET (list) and POST (schedule) on /api/sessions/."""
    if request.method == "GET":
        patient_id = request.GET.get("patient_id")
        therapist_id = request.GET.get("therapist_id")
        status = request.GET.get("status", "")
        sessions = session_service.list_sessions(
            patient_id=int(patient_id) if patient_id else None,
            therapist_id=int(therapist_id) if therapist_id else None,
            status=status,
        )
        return ok([serialize_session(s) for s in sessions])

    if request.method == "POST":
        session = session_service.schedule_session(parse_json_body(request))
        return ok(serialize_session(session), status=201)

    return method_not_allowed(["GET", "POST"])


def session_detail(request: HttpRequest, session_id: int) -> JsonResponse:
    """Handle GET on /api/sessions/<id>/."""
    if request.method == "GET":
        session = session_service.get_session(session_id)
        return ok(serialize_session(session))
    return method_not_allowed(["GET"])


@csrf_exempt
@require_POST
def complete_session(request: HttpRequest, session_id: int) -> JsonResponse:
    """Mark a session as completed."""
    payload = parse_json_body(request)
    session = session_service.complete_session(
        session_id,
        clinical_notes=payload.get("clinical_notes", ""),
    )
    return ok(serialize_session(session))


@csrf_exempt
@require_POST
def cancel_session(request: HttpRequest, session_id: int) -> JsonResponse:
    """Cancel a scheduled session."""
    payload = parse_json_body(request)
    session = session_service.cancel_session(
        session_id,
        reason=payload.get("reason", ""),
    )
    return ok(serialize_session(session))
