"""Shared domain constants and choice definitions."""

from django.db import models


class GMFCSLevel(models.TextChoices):
    """Gross Motor Function Classification System levels (I to V)."""

    LEVEL_I = "I", "Level I - Walks without limitations"
    LEVEL_II = "II", "Level II - Walks with limitations"
    LEVEL_III = "III", "Level III - Walks using hand-held mobility device"
    LEVEL_IV = "IV", "Level IV - Self-mobility with limitations"
    LEVEL_V = "V", "Level V - Transported in manual wheelchair"


class TherapyType(models.TextChoices):
    """Supported Cerebral Palsy therapy disciplines."""

    PHYSICAL = "physical", "Physical Therapy"
    OCCUPATIONAL = "occupational", "Occupational Therapy"
    SPEECH = "speech", "Speech & Language Therapy"
    AQUATIC = "aquatic", "Aquatic Therapy"


class SessionStatus(models.TextChoices):
    """Lifecycle states for a scheduled therapy session."""

    SCHEDULED = "scheduled", "Scheduled"
    COMPLETED = "completed", "Completed"
    CANCELLED = "cancelled", "Cancelled"
    NO_SHOW = "no_show", "No Show"


class InvoiceStatus(models.TextChoices):
    """Billing states for a patient invoice."""

    DRAFT = "draft", "Draft"
    ISSUED = "issued", "Issued"
    PARTIAL = "partial", "Partially Paid"
    PAID = "paid", "Paid"
    VOID = "void", "Void"


class PaymentMethod(models.TextChoices):
    """Accepted payment methods."""

    CASH = "cash", "Cash"
    CARD = "card", "Card"
    BANK_TRANSFER = "bank_transfer", "Bank Transfer"
    INSURANCE = "insurance", "Insurance"
