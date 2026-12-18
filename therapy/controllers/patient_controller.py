"""HTTP controllers for patient management endpoints."""

from django.http import HttpRequest, JsonResponse
from django.views.decorators.csrf import csrf_exempt

from therapy.controllers.base import method_not_allowed, ok, parse_json_body, serialize_patient
from therapy.services import patient_service


@csrf_exempt
def patient_collection(request: HttpRequest) -> JsonResponse:
    """Handle GET (list) and POST (create) on /api/patients/."""
    if request.method == "GET":
        active_only = request.GET.get("active_only", "true").lower() != "false"
        search = request.GET.get("search", "")
        patients = patient_service.list_patients(active_only=active_only, search=search)
        return ok([serialize_patient(p) for p in patients])

    if request.method == "POST":
        patient = patient_service.create_patient(parse_json_body(request))
        return ok(serialize_patient(patient), status=201)

    return method_not_allowed(["GET", "POST"])


@csrf_exempt
def patient_detail(request: HttpRequest, patient_id: int) -> JsonResponse:
    """Handle GET and PATCH on /api/patients/<id>/."""
    if request.method == "GET":
        patient = patient_service.get_patient(patient_id)
        return ok(serialize_patient(patient))

    if request.method in {"PATCH", "PUT"}:
        patient = patient_service.update_patient(patient_id, parse_json_body(request))
        return ok(serialize_patient(patient))

    return method_not_allowed(["GET", "PATCH", "PUT"])
