"""Domain exceptions for Almacén IA.

All domain errors inherit from `WarehouseDomainError` (which subclasses `ValueError`),
making it easy for inbound adapters (FastAPI, Telegram) to catch either specific
business errors or any domain violation uniformly.
"""


class WarehouseDomainError(ValueError):
    """Base error for any domain business rule violation."""


class InvalidItemError(WarehouseDomainError):
    """Raised when an Item violates its domain invariants."""


class InvalidLocationError(WarehouseDomainError):
    """Raised when a Location violates its domain invariants."""


class InvalidWorkSiteError(WarehouseDomainError):
    """Raised when a WorkSite violates its domain invariants."""


class InvalidMovementError(WarehouseDomainError):
    """Raised when a Movement violates its domain invariants."""


class EntityNotFoundError(WarehouseDomainError):
    """Raised when a use case references a non-existent entity."""


class InactiveWorkSiteError(WarehouseDomainError):
    """Raised when attempting to impute a stock exit to an inactive work site."""


class InsufficientStockError(WarehouseDomainError):
    """Raised when attempting to move more stock than available at the source location."""
