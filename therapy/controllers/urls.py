"""URL routing for the therapy API controllers."""

from django.urls import path

from therapy.controllers import (
    billing_controller,
    health_controller,
    patient_controller,
    session_controller,
    therapist_controller,
)

urlpatterns = [
    path("health/", health_controller.health_check, name="health-check"),
    path("patients/", patient_controller.patient_collection, name="patient-collection"),
    path("patients/<int:patient_id>/", patient_controller.patient_detail, name="patient-detail"),
    path("therapists/", therapist_controller.therapist_collection, name="therapist-collection"),
    path(
        "therapists/<int:therapist_id>/",
        therapist_controller.therapist_detail,
        name="therapist-detail",
    ),
    path("sessions/", session_controller.session_collection, name="session-collection"),
    path("sessions/<int:session_id>/", session_controller.session_detail, name="session-detail"),
    path(
        "sessions/<int:session_id>/complete/",
        session_controller.complete_session,
        name="session-complete",
    ),
    path(
        "sessions/<int:session_id>/cancel/",
        session_controller.cancel_session,
        name="session-cancel",
    ),
    path("invoices/", billing_controller.invoice_collection, name="invoice-collection"),
    path("invoices/<int:invoice_id>/", billing_controller.invoice_detail, name="invoice-detail"),
    path(
        "invoices/<int:invoice_id>/payments/",
        billing_controller.record_payment,
        name="invoice-record-payment",
    ),
]
