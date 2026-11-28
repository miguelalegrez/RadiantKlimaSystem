"""Tests unitarios de la entidad Ubicacion."""

import pytest

from almacen.domain.excepciones import UbicacionInvalidaError
from almacen.domain.ubicacion import TipoUbicacion, Ubicacion


def test_crear_ubicacion_valida_normaliza_campos() -> None:
    ubicacion = Ubicacion(
        codigo="  furgo-01 ",
        nombre="  Furgoneta Técnico 1  ",
        tipo=TipoUbicacion.FURGONETA,
    )
    assert ubicacion.codigo == "FURGO-01"
    assert ubicacion.nombre == "Furgoneta Técnico 1"
    assert ubicacion.tipo is TipoUbicacion.FURGONETA


@pytest.mark.parametrize("codigo_invalido", ["", "   ", "\t\n"])
def test_ubicacion_rechaza_codigo_vacio(codigo_invalido: str) -> None:
    with pytest.raises(UbicacionInvalidaError, match="código"):
        Ubicacion(codigo=codigo_invalido, nombre="Almacén Central", tipo=TipoUbicacion.ALMACEN)


@pytest.mark.parametrize("nombre_invalido", ["", "   "])
def test_ubicacion_rechaza_nombre_vacio(nombre_invalido: str) -> None:
    with pytest.raises(UbicacionInvalidaError, match="nombre"):
        Ubicacion(codigo="ALM-01", nombre=nombre_invalido, tipo=TipoUbicacion.ALMACEN)


@pytest.mark.parametrize("valor_no_texto", [None, 123])
def test_ubicacion_rechaza_tipos_no_texto(valor_no_texto: object) -> None:
    with pytest.raises(UbicacionInvalidaError):
        Ubicacion(codigo=valor_no_texto, nombre="Almacén", tipo=TipoUbicacion.ALMACEN)  # type: ignore[arg-type]


@pytest.mark.parametrize("tipo_invalido", ["almacen", "furgoneta", 123, None])
def test_ubicacion_rechaza_tipo_invalido(tipo_invalido: object) -> None:
    with pytest.raises(UbicacionInvalidaError):
        Ubicacion(codigo="ALM-01", nombre="Almacén", tipo=tipo_invalido)  # type: ignore[arg-type]
