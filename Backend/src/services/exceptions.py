class ServiceError(Exception):
    """Base exception for business/service layer errors."""


class NotFoundException(ServiceError):
    """Raised when a requested resource does not exist."""


class ConflictException(ServiceError):
    """Raised when an operation violates a uniqueness or state conflict."""


class BusinessRuleException(ServiceError):
    """Raised when a domain business rule is violated (e.g., course quota full)."""


class UnauthorizedException(ServiceError):
    """Raised when an unauthorized request is made."""


class ForbiddenException(ServiceError):
    """Raised when an authenticated user lacks permissions for an action."""
