"""Domain entity: Item.

Hexagonal architecture rule:
- This module belongs to `domain/`. It MUST NOT import FastAPI, Pydantic, SQLAlchemy, or Telegram.
- Pure Python standard library only (`dataclasses`).
"""

from dataclasses import dataclass

from almacen.domain.exceptions import InvalidItemError


@dataclass
class Item:
    """Represents a stockable material (cooling ceiling panels, manifolds, AC units, etc.)."""

    code: str
    name: str
    unit_of_measure: str
    min_stock: int = 0

    def __post_init__(self) -> None:
        self.code = _validate_non_empty_text(self.code, "code").upper()
        self.name = _validate_non_empty_text(self.name, "name")
        self.unit_of_measure = _validate_non_empty_text(
            self.unit_of_measure, "unit_of_measure"
        ).lower()
        _validate_non_negative_int(self.min_stock, "min_stock")

    def is_below_minimum(self, current_stock: int) -> bool:
        _validate_non_negative_int(current_stock, "current_stock")
        return current_stock <= self.min_stock


def _validate_non_empty_text(value: str, field_name: str) -> str:
    if not isinstance(value, str):
        raise InvalidItemError(f"Field '{field_name}' must be a string.")
    cleaned = value.strip()
    if not cleaned:
        raise InvalidItemError(f"Field '{field_name}' cannot be empty.")
    return cleaned


def _validate_non_negative_int(value: int, field_name: str) -> None:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise InvalidItemError(
            f"Field '{field_name}' must be an integer greater than or equal to 0."
        )
