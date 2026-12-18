"""Middleware that converts domain exceptions into structured JSON responses."""

import logging
from typing import Callable

from django.http import HttpRequest, HttpResponse, JsonResponse

from therapy.services.exceptions import DomainError

logger = logging.getLogger("therapy.errors")


class JsonExceptionMiddleware:
    """Catches DomainError subclasses on API routes and returns JSON errors."""

    def __init__(self, get_response: Callable[[HttpRequest], HttpResponse]) -> None:
        self.get_response = get_response

    def __call__(self, request: HttpRequest) -> HttpResponse:
        return self.get_response(request)

    def process_exception(self, request: HttpRequest, exception: Exception) -> HttpResponse | None:
        """Handle raised exceptions for /api/ requests."""
        if not request.path.startswith("/api/"):
            return None

        if isinstance(exception, DomainError):
            return JsonResponse(
                {"error": exception.code, "message": exception.message},
                status=exception.status_code,
            )

        logger.exception("Unhandled API exception on %s %s", request.method, request.path)
        return JsonResponse(
            {"error": "internal_error", "message": "An unexpected error occurred."},
            status=500,
        )
