"""HTTP controllers for invoicing and payment collection."""

from django.http import HttpRequest, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from therapy.controllers.base import (
    method_not_allowed,
    ok,
    parse_json_body,
    serialize_invoice,
    serialize_payment,
)
from therapy.services import billing_service


@csrf_exempt
def invoice_collection(request: HttpRequest) -> JsonResponse:
    """Handle GET (list) and POST (create) on /api/invoices/."""
    if request.method == "GET":
        patient_id = request.GET.get("patient_id")
        status = request.GET.get("status", "")
        invoices = billing_service.list_invoices(
            patient_id=int(patient_id) if patient_id else None,
            status=status,
        )
        return ok([serialize_invoice(inv) for inv in invoices])

    if request.method == "POST":
        invoice = billing_service.create_invoice(parse_json_body(request))
        return ok(serialize_invoice(invoice), status=201)

    return method_not_allowed(["GET", "POST"])


def invoice_detail(request: HttpRequest, invoice_id: int) -> JsonResponse:
    """Handle GET on /api/invoices/<id>/."""
    if request.method == "GET":
        invoice = billing_service.get_invoice(invoice_id)
        return ok(serialize_invoice(invoice))
    return method_not_allowed(["GET"])


@csrf_exempt
@require_POST
def record_payment(request: HttpRequest, invoice_id: int) -> JsonResponse:
    """Record a payment against an existing invoice."""
    payment = billing_service.record_payment(invoice_id, parse_json_body(request))
    return ok(serialize_payment(payment), status=201)
