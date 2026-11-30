"""Domain entity: Movement.

Immutable ledger entry for every stock inflow, outflow, or internal transfer.
Spec: docs/specs/002-modelo-datos-almacen.md
"""

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from uuid import UUID, uuid4

from almacen.domain.exceptions import InvalidMovementError


class MovementType(StrEnum):
    """Allowed stock movement types in the pilot."""

    IN = "in"
    OUT = "out"
    TRANSFER = "transfer"


@dataclass
class Movement:
    """Represents a material movement between locations or work sites."""

    movement_type: MovementType
    item_code: str
    quantity: int
    source_location_code: str | None = None
    destination_location_code: str | None = None
    work_site_code: str | None = None
    serial_number: str | None = None
    notes: str | None = None
    occurred_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    id: UUID = field(default_factory=uuid4)

    def __post_init__(self) -> None:
        if not isinstance(self.movement_type, MovementType):
            raise InvalidMovementError(
                "Field 'movement_type' must be a valid MovementType instance."
            )

        self.item_code = _validate_required_code(self.item_code, "item_code")
        _validate_positive_int(self.quantity, "quantity")

        self.source_location_code = _normalize_optional_code(
            self.source_location_code, "source_location_code"
        )
        self.destination_location_code = _normalize_optional_code(
            self.destination_location_code, "destination_location_code"
        )
        self.work_site_code = _normalize_optional_code(self.work_site_code, "work_site_code")

        self.serial_number = _normalize_optional_text(self.serial_number, "serial_number")
        self.notes = _normalize_optional_text(self.notes, "notes")

        if not isinstance(self.occurred_at, datetime) or self.occurred_at.tzinfo is None:
            raise InvalidMovementError(
                "Field 'occurred_at' must be a timezone-aware datetime (e.g. datetime.now(UTC))."
            )
        if not isinstance(self.id, UUID):
            raise InvalidMovementError("Field 'id' must be a valid UUID.")

        self._validate_rules_by_type()

    def _validate_rules_by_type(self) -> None:
        match self.movement_type:
            case MovementType.IN:
                if self.destination_location_code is None:
                    raise InvalidMovementError("An IN movement requires a destination location.")
                if self.source_location_code is not None or self.work_site_code is not None:
                    raise InvalidMovementError(
                        "An IN movement cannot have a source location or work site."
                    )

            case MovementType.OUT:
                if self.source_location_code is None:
                    raise InvalidMovementError("An OUT movement requires a source location.")
                if self.work_site_code is None:
                    raise InvalidMovementError("An OUT movement requires a work site.")
                if self.destination_location_code is not None:
                    raise InvalidMovementError(
                        "An OUT movement cannot have a destination location."
                    )

            case MovementType.TRANSFER:
                if self.source_location_code is None:
                    raise InvalidMovementError("A TRANSFER movement requires a source location.")
                if self.destination_location_code is None:
                    raise InvalidMovementError(
                        "A TRANSFER movement requires a destination location."
                    )
                if self.source_location_code == self.destination_location_code:
                    raise InvalidMovementError(
                        "Source and destination locations cannot be the same."
                    )
                if self.work_site_code is not None:
                    raise InvalidMovementError("A TRANSFER movement cannot have a work site.")


def _validate_required_code(value: str, field_name: str) -> str:
    if not isinstance(value, str):
        raise InvalidMovementError(f"Field '{field_name}' must be a string.")
    cleaned = value.strip().upper()
    if not cleaned:
        raise InvalidMovementError(f"Field '{field_name}' cannot be empty.")
    return cleaned


def _normalize_optional_code(value: str | None, field_name: str) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str):
        raise InvalidMovementError(f"Field '{field_name}' must be a string or None.")
    cleaned = value.strip().upper()
    if not cleaned:
        raise InvalidMovementError(f"Field '{field_name}' cannot be an empty string.")
    return cleaned


def _normalize_optional_text(value: str | None, field_name: str) -> str | None:
    if value is None:
        return None
    if not isinstance(value, str):
        raise InvalidMovementError(f"Field '{field_name}' must be a string or None.")
    cleaned = value.strip()
    return cleaned if cleaned else None


def _validate_positive_int(value: int, field_name: str) -> None:
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise InvalidMovementError(f"Field '{field_name}' must be an integer greater than 0.")
