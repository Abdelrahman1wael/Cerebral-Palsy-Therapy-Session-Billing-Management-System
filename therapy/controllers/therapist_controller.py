"""HTTP controllers for therapist management endpoints."""

from django.http import HttpRequest, JsonResponse
from django.views.decorators.csrf import csrf_exempt

from therapy.controllers.base import method_not_allowed, ok, parse_json_body, serialize_therapist
from therapy.services import therapist_service


@csrf_exempt
def therapist_collection(request: HttpRequest) -> JsonResponse:
    """Handle GET (list) and POST (create) on /api/therapists/."""
    if request.method == "GET":
        active_only = request.GET.get("active_only", "true").lower() != "false"
        specialty = request.GET.get("specialty", "")
        therapists = therapist_service.list_therapists(active_only=active_only, specialty=specialty)
        return ok([serialize_therapist(t) for t in therapists])

    if request.method == "POST":
        therapist = therapist_service.create_therapist(parse_json_body(request))
        return ok(serialize_therapist(therapist), status=201)

    return method_not_allowed(["GET", "POST"])


@csrf_exempt
def therapist_detail(request: HttpRequest, therapist_id: int) -> JsonResponse:
    """Handle GET and PATCH on /api/therapists/<id>/."""
    if request.method == "GET":
        therapist = therapist_service.get_therapist(therapist_id)
        return ok(serialize_therapist(therapist))

    if request.method in {"PATCH", "PUT"}:
        therapist = therapist_service.update_therapist(therapist_id, parse_json_body(request))
        return ok(serialize_therapist(therapist))

    return method_not_allowed(["GET", "PATCH", "PUT"])
