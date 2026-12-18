"""Abstract base models shared across the therapy domain."""

from django.db import models


class TimestampedModel(models.Model):
    """Adds automatic created_at and updated_at audit timestamps."""

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True
