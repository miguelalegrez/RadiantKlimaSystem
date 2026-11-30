"""Outbound persistence ports (repository interfaces) using typing.Protocol."""

from typing import Protocol

from almacen.domain.item import Item
from almacen.domain.location import Location
from almacen.domain.movement import Movement
from almacen.domain.work_site import WorkSite


class ItemRepository(Protocol):
    """Port for persisting and querying items."""

    def save(self, item: Item) -> None: ...
    def find_by_code(self, code: str) -> Item | None: ...
    def list_all(self) -> list[Item]: ...


class LocationRepository(Protocol):
    """Port for persisting and querying stock locations."""

    def save(self, location: Location) -> None: ...
    def find_by_code(self, code: str) -> Location | None: ...
    def list_all(self) -> list[Location]: ...


class WorkSiteRepository(Protocol):
    """Port for persisting and querying work sites."""

    def save(self, work_site: WorkSite) -> None: ...
    def find_by_code(self, code: str) -> WorkSite | None: ...
    def list_all(self) -> list[WorkSite]: ...


class MovementRepository(Protocol):
    """Port for persisting movements and computing stock balances."""

    def save(self, movement: Movement) -> None: ...
    def get_stock(self, item_code: str, location_code: str) -> int: ...
    def list_by_item(self, item_code: str) -> list[Movement]: ...
