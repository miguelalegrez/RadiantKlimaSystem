"""Unit tests for the `RecordMovement` use case using in-memory fake repositories."""

import pytest

from almacen.application.record_movement import RecordMovement
from almacen.domain.exceptions import (
    EntityNotFoundError,
    InactiveWorkSiteError,
    InsufficientStockError,
)
from almacen.domain.item import Item
from almacen.domain.location import Location, LocationType
from almacen.domain.movement import Movement, MovementType
from almacen.domain.work_site import WorkSite


class InMemoryItemRepository:
    def __init__(self) -> None:
        self._items: dict[str, Item] = {}

    def save(self, item: Item) -> None:
        self._items[item.code] = item

    def find_by_code(self, code: str) -> Item | None:
        return self._items.get(code.upper())

    def list_all(self) -> list[Item]:
        return list(self._items.values())


class InMemoryLocationRepository:
    def __init__(self) -> None:
        self._locations: dict[str, Location] = {}

    def save(self, location: Location) -> None:
        self._locations[location.code] = location

    def find_by_code(self, code: str) -> Location | None:
        return self._locations.get(code.upper())

    def list_all(self) -> list[Location]:
        return list(self._locations.values())


class InMemoryWorkSiteRepository:
    def __init__(self) -> None:
        self._sites: dict[str, WorkSite] = {}

    def save(self, work_site: WorkSite) -> None:
        self._sites[work_site.code] = work_site

    def find_by_code(self, code: str) -> WorkSite | None:
        return self._sites.get(code.upper())

    def list_all(self) -> list[WorkSite]:
        return list(self._sites.values())


class InMemoryMovementRepository:
    def __init__(self) -> None:
        self._movements: list[Movement] = []

    def save(self, movement: Movement) -> None:
        self._movements.append(movement)

    def get_stock(self, item_code: str, location_code: str) -> int:
        item_key = item_code.upper()
        loc_key = location_code.upper()
        total = 0
        for mov in self._movements:
            if mov.item_code != item_key:
                continue
            if mov.destination_location_code == loc_key:
                total += mov.quantity
            if mov.source_location_code == loc_key:
                total -= mov.quantity
        return total

    def list_by_item(self, item_code: str) -> list[Movement]:
        item_key = item_code.upper()
        return [m for m in self._movements if m.item_code == item_key]


def _build_use_case() -> tuple[
    RecordMovement,
    InMemoryItemRepository,
    InMemoryLocationRepository,
    InMemoryWorkSiteRepository,
    InMemoryMovementRepository,
]:
    item_repo = InMemoryItemRepository()
    location_repo = InMemoryLocationRepository()
    work_site_repo = InMemoryWorkSiteRepository()
    movement_repo = InMemoryMovementRepository()

    item_repo.save(Item(code="PANEL-01", name="Cooling panel", unit_of_measure="unit"))
    location_repo.save(
        Location(code="WH-CENTRAL", name="Central", location_type=LocationType.WAREHOUSE)
    )
    location_repo.save(Location(code="VAN-01", name="Van 1", location_type=LocationType.VAN))
    work_site_repo.save(WorkSite(code="SITE-01", name="Main St", active=True))
    work_site_repo.save(WorkSite(code="SITE-CLOSED", name="Old project", active=False))

    use_case = RecordMovement(item_repo, location_repo, work_site_repo, movement_repo)
    return use_case, item_repo, location_repo, work_site_repo, movement_repo


def test_record_in_transfer_and_out_updates_stock_correctly() -> None:
    use_case, _, _, _, movement_repo = _build_use_case()

    use_case.execute(
        Movement(
            movement_type=MovementType.IN,
            item_code="PANEL-01",
            quantity=20,
            destination_location_code="WH-CENTRAL",
        )
    )
    assert movement_repo.get_stock("PANEL-01", "WH-CENTRAL") == 20

    use_case.execute(
        Movement(
            movement_type=MovementType.TRANSFER,
            item_code="PANEL-01",
            quantity=8,
            source_location_code="WH-CENTRAL",
            destination_location_code="VAN-01",
        )
    )
    assert movement_repo.get_stock("PANEL-01", "WH-CENTRAL") == 12
    assert movement_repo.get_stock("PANEL-01", "VAN-01") == 8

    use_case.execute(
        Movement(
            movement_type=MovementType.OUT,
            item_code="PANEL-01",
            quantity=5,
            source_location_code="VAN-01",
            work_site_code="SITE-01",
        )
    )
    assert movement_repo.get_stock("PANEL-01", "VAN-01") == 3


def test_rejects_unknown_item() -> None:
    use_case, *_ = _build_use_case()
    with pytest.raises(EntityNotFoundError):
        use_case.execute(
            Movement(
                movement_type=MovementType.IN,
                item_code="UNKNOWN",
                quantity=5,
                destination_location_code="WH-CENTRAL",
            )
        )


def test_rejects_unknown_location() -> None:
    use_case, *_ = _build_use_case()
    with pytest.raises(EntityNotFoundError):
        use_case.execute(
            Movement(
                movement_type=MovementType.IN,
                item_code="PANEL-01",
                quantity=5,
                destination_location_code="VAN-99",
            )
        )


def test_rejects_inactive_work_site() -> None:
    use_case, *_ = _build_use_case()
    use_case.execute(
        Movement(
            movement_type=MovementType.IN,
            item_code="PANEL-01",
            quantity=10,
            destination_location_code="VAN-01",
        )
    )
    with pytest.raises(InactiveWorkSiteError):
        use_case.execute(
            Movement(
                movement_type=MovementType.OUT,
                item_code="PANEL-01",
                quantity=2,
                source_location_code="VAN-01",
                work_site_code="SITE-CLOSED",
            )
        )


def test_rejects_out_when_insufficient_stock() -> None:
    use_case, *_ = _build_use_case()
    with pytest.raises(InsufficientStockError):
        use_case.execute(
            Movement(
                movement_type=MovementType.OUT,
                item_code="PANEL-01",
                quantity=3,
                source_location_code="VAN-01",
                work_site_code="SITE-01",
            )
        )


def test_rejects_transfer_when_insufficient_stock() -> None:
    use_case, *_ = _build_use_case()
    use_case.execute(
        Movement(
            movement_type=MovementType.IN,
            item_code="PANEL-01",
            quantity=4,
            destination_location_code="WH-CENTRAL",
        )
    )
    with pytest.raises(InsufficientStockError):
        use_case.execute(
            Movement(
                movement_type=MovementType.TRANSFER,
                item_code="PANEL-01",
                quantity=5,
                source_location_code="WH-CENTRAL",
                destination_location_code="VAN-01",
            )
        )
