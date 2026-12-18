"""App configuration for the therapy management and billing app."""

from django.apps import AppConfig


class TherapyConfig(AppConfig):
    """Configuration for the therapy application."""

    default_auto_field = "django.db.models.BigAutoField"
    name = "therapy"
    verbose_name = "CP Therapy & Billing"
