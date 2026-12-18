"""Health-check controller for service readiness."""

from django.http import HttpRequest, JsonResponse
from django.views.decorators.http import require_GET

from therapy.controllers.base import ok


@require_GET
def health_check(request: HttpRequest) -> JsonResponse:
    """Return service health status."""
    return ok({"status": "healthy", "service": "cp-therapy-billing"})
