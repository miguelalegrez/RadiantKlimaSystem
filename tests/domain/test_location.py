"""Unit tests for the `Location` domain entity."""

import pytest

from almacen.domain.exceptions import InvalidLocationError
from almacen.domain.location import Location, LocationType


def test_create_valid_location_normalizes_fields() -> None:
    location = Location(
        code="  van-01 ",
        name="  Technician Van 1  ",
        location_type=LocationType.VAN,
    )
    assert location.code == "VAN-01"
    assert location.name == "Technician Van 1"
    assert location.location_type is LocationType.VAN


@pytest.mark.parametrize("invalid_code", ["", "   ", "\t\n"])
def test_location_rejects_empty_code(invalid_code: str) -> None:
    with pytest.raises(InvalidLocationError, match="code"):
        Location(code=invalid_code, name="Central Warehouse", location_type=LocationType.WAREHOUSE)


@pytest.mark.parametrize("invalid_name", ["", "   "])
def test_location_rejects_empty_name(invalid_name: str) -> None:
    with pytest.raises(InvalidLocationError, match="name"):
        Location(code="WH-01", name=invalid_name, location_type=LocationType.WAREHOUSE)


@pytest.mark.parametrize("non_string", [None, 123])
def test_location_rejects_non_string_fields(non_string: object) -> None:
    with pytest.raises(InvalidLocationError):
        Location(code=non_string, name="Warehouse", location_type=LocationType.WAREHOUSE)  # type: ignore[arg-type]


@pytest.mark.parametrize("invalid_type", ["warehouse", "van", 123, None])
def test_location_rejects_invalid_type(invalid_type: object) -> None:
    with pytest.raises(InvalidLocationError):
        Location(code="WH-01", name="Warehouse", location_type=invalid_type)  # type: ignore[arg-type]
