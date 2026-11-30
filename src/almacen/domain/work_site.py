"""Domain entity: WorkSite.

Represents an installation project / job site to which material exits are imputed.
"""

from dataclasses import dataclass

from almacen.domain.exceptions import InvalidWorkSiteError


@dataclass
class WorkSite:
    """Installation project / work site (e.g. SITE-2026-01)."""

    code: str
    name: str
    active: bool = True

    def __post_init__(self) -> None:
        self.code = _validate_non_empty_text(self.code, "code").upper()
        self.name = _validate_non_empty_text(self.name, "name")
        if not isinstance(self.active, bool):
            raise InvalidWorkSiteError("Field 'active' must be a boolean.")


def _validate_non_empty_text(value: str, field_name: str) -> str:
    if not isinstance(value, str):
        raise InvalidWorkSiteError(f"Field '{field_name}' must be a string.")
    cleaned = value.strip()
    if not cleaned:
        raise InvalidWorkSiteError(f"Field '{field_name}' cannot be empty.")
    return cleaned
