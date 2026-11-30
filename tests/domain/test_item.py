"""Unit tests for the `Item` domain entity."""

import pytest

from almacen.domain.exceptions import InvalidItemError
from almacen.domain.item import Item


def test_create_valid_item_normalizes_fields() -> None:
    item = Item(
        code="  panel-tr-01  ",
        name="  Cooling ceiling panel 120x60  ",
        unit_of_measure="  UNIT  ",
        min_stock=10,
    )

    assert item.code == "PANEL-TR-01"
    assert item.name == "Cooling ceiling panel 120x60"
    assert item.unit_of_measure == "unit"
    assert item.min_stock == 10


def test_min_stock_defaults_to_zero() -> None:
    item = Item(
        code="MAN-06",
        name="6-way manifold",
        unit_of_measure="unit",
    )

    assert item.min_stock == 0


@pytest.mark.parametrize("invalid_code", ["", "   ", "\t\n"])
def test_rejects_empty_or_whitespace_code(invalid_code: str) -> None:
    with pytest.raises(InvalidItemError, match="code"):
        Item(code=invalid_code, name="6-way manifold", unit_of_measure="unit")


@pytest.mark.parametrize("invalid_name", ["", "   ", "\n"])
def test_rejects_empty_or_whitespace_name(invalid_name: str) -> None:
    with pytest.raises(InvalidItemError, match="name"):
        Item(code="MAN-06", name=invalid_name, unit_of_measure="unit")


@pytest.mark.parametrize("invalid_unit", ["", "   "])
def test_rejects_empty_or_whitespace_unit_of_measure(invalid_unit: str) -> None:
    with pytest.raises(InvalidItemError, match="unit_of_measure"):
        Item(code="MAN-06", name="6-way manifold", unit_of_measure=invalid_unit)


@pytest.mark.parametrize("invalid_field", [None, 123])
def test_rejects_non_string_text_fields(invalid_field: object) -> None:
    with pytest.raises(InvalidItemError):
        Item(code=invalid_field, name="6-way manifold", unit_of_measure="unit")  # type: ignore[arg-type]

    with pytest.raises(InvalidItemError):
        Item(code="MAN-06", name=invalid_field, unit_of_measure="unit")  # type: ignore[arg-type]

    with pytest.raises(InvalidItemError):
        Item(code="MAN-06", name="6-way manifold", unit_of_measure=invalid_field)  # type: ignore[arg-type]


@pytest.mark.parametrize("invalid_stock", [-1, -100, True, False, 1.5, "10"])
def test_rejects_invalid_min_stock(invalid_stock: object) -> None:
    with pytest.raises(InvalidItemError, match="min_stock"):
        Item(
            code="PANEL-TR-01",
            name="Cooling ceiling panel",
            unit_of_measure="unit",
            min_stock=invalid_stock,  # type: ignore[arg-type]
        )


@pytest.mark.parametrize(
    ("min_stock", "current_stock", "expected"),
    [
        (10, 0, True),
        (10, 9, True),
        (10, 10, True),
        (10, 11, False),
        (0, 0, True),
        (0, 1, False),
    ],
)
def test_is_below_minimum(min_stock: int, current_stock: int, expected: bool) -> None:
    item = Item(
        code="PANEL-TR-01",
        name="Cooling ceiling panel",
        unit_of_measure="unit",
        min_stock=min_stock,
    )

    assert item.is_below_minimum(current_stock) is expected


@pytest.mark.parametrize("invalid_current_stock", [-1, -50, True, False, 2.5, "5"])
def test_is_below_minimum_rejects_invalid_stock(invalid_current_stock: object) -> None:
    item = Item(
        code="PANEL-TR-01",
        name="Cooling ceiling panel",
        unit_of_measure="unit",
        min_stock=5,
    )

    with pytest.raises(InvalidItemError, match="current_stock"):
        item.is_below_minimum(invalid_current_stock)  # type: ignore[arg-type]
