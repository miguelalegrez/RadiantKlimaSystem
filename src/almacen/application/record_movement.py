"""Use case: RecordMovement.

Coordinates domain entities and persistence ports to record a stock movement
safely (checking entity existence, active work site, and available stock).
Spec: docs/specs/002-modelo-datos-almacen.md
"""

from almacen.domain.exceptions import (
    EntityNotFoundError,
    InactiveWorkSiteError,
    InsufficientStockError,
)
from almacen.domain.movement import Movement, MovementType
from almacen.ports.repositories import (
    ItemRepository,
    LocationRepository,
    MovementRepository,
    WorkSiteRepository,
)


class RecordMovement:
    """Use case equivalent to a Spring `@Service` with constructor injection."""

    def __init__(
        self,
        item_repo: ItemRepository,
        location_repo: LocationRepository,
        work_site_repo: WorkSiteRepository,
        movement_repo: MovementRepository,
    ) -> None:
        self._item_repo = item_repo
        self._location_repo = location_repo
        self._work_site_repo = work_site_repo
        self._movement_repo = movement_repo

    def execute(self, movement: Movement) -> Movement:

        # Validate existence of related entities
        if self._item_repo.find_by_code(movement.item_code) is None:
            raise EntityNotFoundError(f"Item '{movement.item_code}' not found.")

        # Validate existence of source and destination locations
        if (
            movement.source_location_code is not None
            and self._location_repo.find_by_code(movement.source_location_code) is None
        ):
            raise EntityNotFoundError(
                f"Source location '{movement.source_location_code}' not found."
            )

        # Validate existence of destination location
        if (
            movement.destination_location_code is not None
            and self._location_repo.find_by_code(movement.destination_location_code) is None
        ):
            raise EntityNotFoundError(
                f"Destination location '{movement.destination_location_code}' not found."
            )

        # Validate existence and status of work site
        if movement.work_site_code is not None:
            work_site = self._work_site_repo.find_by_code(movement.work_site_code)
            if work_site is None:
                raise EntityNotFoundError(f"Work site '{movement.work_site_code}' not found.")
            if not work_site.active:
                raise InactiveWorkSiteError(f"Work site '{movement.work_site_code}' is inactive.")

        # Validate stock availability for OUT and TRANSFER movements
        if movement.movement_type in {MovementType.OUT, MovementType.TRANSFER}:
            if movement.source_location_code is None:
                raise ValueError(
                    "Source location code must be provided for OUT or TRANSFER movements."
                )

            current_stock = self._movement_repo.get_stock(
                movement.item_code, movement.source_location_code
            )
            if current_stock < movement.quantity:
                raise InsufficientStockError(
                    f"Insufficient stock for item '{movement.item_code}' "
                    f"at location '{movement.source_location_code}'. "
                    f"Current stock: {current_stock}, requested: {movement.quantity}."
                )

        # Save the movement
        self._movement_repo.save(movement)
        return movement
