"""Domain exception hierarchy for service and controller layers."""


class DomainError(Exception):
    """Base class for expected business-rule and validation failures."""

    status_code = 400
    code = "domain_error"

    def __init__(self, message: str, *, code: str | None = None, status_code: int | None = None) -> None:
        super().__init__(message)
        self.message = message
        if code is not None:
            self.code = code
        if status_code is not None:
            self.status_code = status_code


class NotFoundError(DomainError):
    """Raised when a requested entity does not exist."""

    status_code = 404
    code = "not_found"


class ValidationError(DomainError):
    """Raised when input data fails business validation."""

    status_code = 400
    code = "validation_error"


class ConflictError(DomainError):
    """Raised when an operation conflicts with existing state (e.g. double booking)."""

    status_code = 409
    code = "conflict"
