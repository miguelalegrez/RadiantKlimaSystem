"""Unit tests for the `WorkSite` domain entity."""

import pytest

from almacen.domain.exceptions import InvalidWorkSiteError
from almacen.domain.work_site import WorkSite


def test_create_valid_work_site_normalizes_fields_and_defaults_active() -> None:
    site = WorkSite(code="  site-2026-01 ", name="  14 Main Street Residence  ")
    assert site.code == "SITE-2026-01"
    assert site.name == "14 Main Street Residence"
    assert site.active is True


def test_create_inactive_work_site() -> None:
    site = WorkSite(code="SITE-2025-99", name="Downtown Shop", active=False)
    assert site.active is False


@pytest.mark.parametrize("invalid_code", ["", "   ", "\n"])
def test_work_site_rejects_empty_code(invalid_code: str) -> None:
    with pytest.raises(InvalidWorkSiteError, match="code"):
        WorkSite(code=invalid_code, name="14 Main Street")


@pytest.mark.parametrize("invalid_name", ["", "   "])
def test_work_site_rejects_empty_name(invalid_name: str) -> None:
    with pytest.raises(InvalidWorkSiteError, match="name"):
        WorkSite(code="SITE-01", name=invalid_name)


@pytest.mark.parametrize("invalid_active", [1, 0, "true", None])
def test_work_site_rejects_non_boolean_active(invalid_active: object) -> None:
    with pytest.raises(InvalidWorkSiteError, match="active"):
        WorkSite(code="SITE-01", name="14 Main Street", active=invalid_active)  # type: ignore[arg-type]
