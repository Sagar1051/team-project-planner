"""Domain exceptions. The HTTP layer maps each to a status code."""


class PlannerError(Exception):
    status = 400


class ValidationError(PlannerError):
    """Malformed / out-of-range input."""
    status = 400


class NotFoundError(PlannerError):
    status = 404


class ConflictError(PlannerError):
    """Valid input that conflicts with current state (duplicates, closed board...)."""
    status = 409
