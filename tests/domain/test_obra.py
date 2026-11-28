"""Tests unitarios de la entidad Obra."""

import pytest

from almacen.domain.excepciones import ObraInvalidaError
from almacen.domain.obra import Obra


def test_crear_obra_valida_normaliza_campos_y_activa_por_defecto() -> None:
    obra = Obra(codigo="  obra-2026-01 ", nombre="  Vivienda Calle Mayor 14  ")
    assert obra.codigo == "OBRA-2026-01"
    assert obra.nombre == "Vivienda Calle Mayor 14"
    assert obra.activa is True


def test_crear_obra_inactiva() -> None:
    obra = Obra(codigo="OBRA-2025-99", nombre="Local Centro", activa=False)
    assert obra.activa is False


@pytest.mark.parametrize("codigo_invalido", ["", "   ", "\n"])
def test_obra_rechaza_codigo_vacio(codigo_invalido: str) -> None:
    with pytest.raises(ObraInvalidaError, match="código"):
        Obra(codigo=codigo_invalido, nombre="Calle Mayor 14")


@pytest.mark.parametrize("nombre_invalido", ["", "   "])
def test_obra_rechaza_nombre_vacio(nombre_invalido: str) -> None:
    with pytest.raises(ObraInvalidaError, match="nombre"):
        Obra(codigo="OBRA-01", nombre=nombre_invalido)


@pytest.mark.parametrize("activa_invalida", [1, 0, "true", None])
def test_obra_rechaza_activa_no_booleano(activa_invalida: object) -> None:
    with pytest.raises(ObraInvalidaError, match="activa"):
        Obra(codigo="OBRA-01", nombre="Calle Mayor 14", activa=activa_invalida)  # type: ignore[arg-type]
