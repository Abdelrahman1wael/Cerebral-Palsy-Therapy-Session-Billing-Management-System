"""Django Admin registrations for CP Therapy & Billing models."""

from django.contrib import admin

from therapy.models import Invoice, Patient, Payment, Therapist, TherapySession


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ("full_name", "gmfcs_level", "guardian_name", "guardian_phone", "is_active")
    list_filter = ("gmfcs_level", "is_active")
    search_fields = ("full_name", "guardian_name")


@admin.register(Therapist)
class TherapistAdmin(admin.ModelAdmin):
    list_display = ("full_name", "specialty", "license_number", "hourly_rate", "is_active")
    list_filter = ("specialty", "is_active")
    search_fields = ("full_name", "license_number")


@admin.register(TherapySession)
class TherapySessionAdmin(admin.ModelAdmin):
    list_display = ("id", "patient", "therapist", "therapy_type", "scheduled_at", "status", "session_fee")
    list_filter = ("status", "therapy_type")
    search_fields = ("patient__full_name", "therapist__full_name")


@admin.register(Invoice)
class InvoiceAdmin(admin.ModelAdmin):
    list_display = ("invoice_number", "patient", "total_amount", "amount_paid", "status", "created_at")
    list_filter = ("status",)
    search_fields = ("invoice_number", "patient__full_name")


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ("invoice", "amount", "method", "reference_number", "paid_at")
    list_filter = ("method",)
