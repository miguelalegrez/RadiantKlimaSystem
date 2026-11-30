"""Domain entity: Location.

Represents a physical place controlled by the company where stock is stored
(central warehouse or technician's van).
"""

from dataclasses import dataclass
from enum import StrEnum

from almacen.domain.exceptions import InvalidLocationError


class LocationType(StrEnum):
    """Allowed stock location types."""

    WAREHOUSE = "warehouse"
    VAN = "van"


@dataclass
class Location:
    """Physical place with its own stock balance (e.g. WH-CENTRAL, VAN-01)."""

    code: str
    name: str
    location_type: LocationType

    def __post_init__(self) -> None:
        self.code = _validate_non_empty_text(self.code, "code").upper()
        self.name = _validate_non_empty_text(self.name, "name")
        if not isinstance(self.location_type, LocationType):
            raise InvalidLocationError(
                "Field 'location_type' must be a valid LocationType instance."
            )


def _validate_non_empty_text(value: str, field_name: str) -> str:
    if not isinstance(value, str):
        raise InvalidLocationError(f"Field '{field_name}' must be a string.")
    cleaned = value.strip()
    if not cleaned:
        raise InvalidLocationError(f"Field '{field_name}' cannot be empty.")
    return cleaned
