"""Unit tests for the `Movement` domain entity."""

import pytest

from almacen.domain.exceptions import InvalidMovementError
from almacen.domain.movement import Movement, MovementType


def test_create_valid_in_movement() -> None:
    mov = Movement(
        movement_type=MovementType.IN,
        item_code=" panel-01 ",
        quantity=20,
        destination_location_code=" wh-central ",
        notes="  Provisional delivery note #123  ",
    )
    assert mov.item_code == "PANEL-01"
    assert mov.destination_location_code == "WH-CENTRAL"
    assert mov.source_location_code is None
    assert mov.work_site_code is None
    assert mov.notes == "Provisional delivery note #123"
    assert mov.occurred_at.tzinfo is not None


def test_create_valid_out_movement() -> None:
    mov = Movement(
        movement_type=MovementType.OUT,
        item_code="AC-DAIKIN-01",
        quantity=1,
        source_location_code="van-01",
        work_site_code="site-2026-01",
        serial_number="  SN-998877  ",
    )
    assert mov.source_location_code == "VAN-01"
    assert mov.work_site_code == "SITE-2026-01"
    assert mov.destination_location_code is None
    assert mov.serial_number == "SN-998877"


def test_create_valid_transfer_movement() -> None:
    mov = Movement(
        movement_type=MovementType.TRANSFER,
        item_code="PANEL-01",
        quantity=10,
        source_location_code="WH-CENTRAL",
        destination_location_code="VAN-01",
    )
    assert mov.source_location_code == "WH-CENTRAL"
    assert mov.destination_location_code == "VAN-01"
    assert mov.work_site_code is None


@pytest.mark.parametrize("invalid_quantity", [0, -1, -50, True, False])
def test_movement_rejects_non_positive_quantity(invalid_quantity: int) -> None:
    with pytest.raises(InvalidMovementError, match="quantity"):
        Movement(
            movement_type=MovementType.IN,
            item_code="PANEL-01",
            quantity=invalid_quantity,
            destination_location_code="WH-CENTRAL",
        )


def test_in_movement_without_destination_fails() -> None:
    with pytest.raises(InvalidMovementError):
        Movement(
            movement_type=MovementType.IN,
            item_code="PANEL-01",
            quantity=5,
        )


def test_in_movement_with_source_or_work_site_fails() -> None:
    with pytest.raises(InvalidMovementError):
        Movement(
            movement_type=MovementType.IN,
            item_code="PANEL-01",
            quantity=5,
            source_location_code="VAN-01",
            destination_location_code="WH-CENTRAL",
        )
    with pytest.raises(InvalidMovementError):
        Movement(
            movement_type=MovementType.IN,
            item_code="PANEL-01",
            quantity=5,
            destination_location_code="WH-CENTRAL",
            work_site_code="SITE-2026-01",
        )


def test_out_movement_without_source_or_work_site_fails() -> None:
    with pytest.raises(InvalidMovementError):
        Movement(
            movement_type=MovementType.OUT,
            item_code="PANEL-01",
            quantity=5,
            source_location_code="VAN-01",
        )
    with pytest.raises(InvalidMovementError):
        Movement(
            movement_type=MovementType.OUT,
            item_code="PANEL-01",
            quantity=5,
            work_site_code="SITE-2026-01",
        )


def test_out_movement_with_destination_fails() -> None:
    with pytest.raises(InvalidMovementError):
        Movement(
            movement_type=MovementType.OUT,
            item_code="PANEL-01",
            quantity=5,
            source_location_code="VAN-01",
            destination_location_code="WH-CENTRAL",
            work_site_code="SITE-2026-01",
        )


def test_transfer_requires_distinct_source_and_destination_without_work_site() -> None:
    with pytest.raises(InvalidMovementError):
        Movement(
            movement_type=MovementType.TRANSFER,
            item_code="PANEL-01",
            quantity=5,
            source_location_code="VAN-01",
            destination_location_code="VAN-01",
        )
    with pytest.raises(InvalidMovementError):
        Movement(
            movement_type=MovementType.TRANSFER,
            item_code="PANEL-01",
            quantity=5,
            source_location_code="WH-CENTRAL",
            destination_location_code="VAN-01",
            work_site_code="SITE-2026-01",
        )
    with pytest.raises(InvalidMovementError):
        Movement(
            movement_type=MovementType.TRANSFER,
            item_code="PANEL-01",
            quantity=5,
            source_location_code="WH-CENTRAL",
        )
