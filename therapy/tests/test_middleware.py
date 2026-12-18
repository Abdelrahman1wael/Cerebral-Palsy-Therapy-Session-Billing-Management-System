"""Tests for custom middleware components."""

from django.test import RequestFactory, TestCase

from therapy.middleware.exception_handler import JsonExceptionMiddleware
from therapy.middleware.request_logging import RequestTimingMiddleware
from therapy.services.exceptions import NotFoundError


class MiddlewareTests(TestCase):
    """Verify request timing header and JSON exception conversion."""

    def setUp(self) -> None:
        self.factory = RequestFactory()

    def test_timing_middleware_adds_header(self) -> None:
        response = self.client.get("/api/health/")
        self.assertEqual(response.status_code, 200)
        self.assertIn("X-Response-Time-Ms", response.headers)

    def test_json_exception_middleware_formats_domain_error(self) -> None:
        middleware = JsonExceptionMiddleware(lambda req: None)  # type: ignore[arg-type]
        request = self.factory.get("/api/patients/999/")
        response = middleware.process_exception(request, NotFoundError("Patient 999 not found."))
        self.assertIsNotNone(response)
        assert response is not None
        self.assertEqual(response.status_code, 404)
        self.assertJSONEqual(
            response.content,
            {"error": "not_found", "message": "Patient 999 not found."},
        )

    def test_request_timing_middleware_direct_call(self) -> None:
        from django.http import HttpResponse

        mw = RequestTimingMiddleware(lambda req: HttpResponse("ok"))
        resp = mw(self.factory.get("/api/health/"))
        self.assertIn("X-Response-Time-Ms", resp.headers)
