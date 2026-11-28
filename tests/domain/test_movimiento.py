"""Tests unitarios de la entidad Movimiento."""

import pytest

from almacen.domain.excepciones import MovimientoInvalidoError
from almacen.domain.movimiento import Movimiento, TipoMovimiento


def test_crear_entrada_valida() -> None:
    mov = Movimiento(
        tipo=TipoMovimiento.ENTRADA,
        articulo_codigo=" placa-01 ",
        cantidad=20,
        ubicacion_destino_codigo=" alm-central ",
        notas="  Albarán provisional #123  ",
    )
    assert mov.articulo_codigo == "PLACA-01"
    assert mov.ubicacion_destino_codigo == "ALM-CENTRAL"
    assert mov.ubicacion_origen_codigo is None
    assert mov.obra_codigo is None
    assert mov.notas == "Albarán provisional #123"
    assert mov.fecha.tzinfo is not None


def test_crear_salida_valida() -> None:
    mov = Movimiento(
        tipo=TipoMovimiento.SALIDA,
        articulo_codigo="AA-DAIKIN-01",
        cantidad=1,
        ubicacion_origen_codigo="furgo-01",
        obra_codigo="obra-2026-01",
        numero_serie="  SN-998877  ",
    )
    assert mov.ubicacion_origen_codigo == "FURGO-01"
    assert mov.obra_codigo == "OBRA-2026-01"
    assert mov.ubicacion_destino_codigo is None
    assert mov.numero_serie == "SN-998877"


def test_crear_traspaso_valido() -> None:
    mov = Movimiento(
        tipo=TipoMovimiento.TRASPASO,
        articulo_codigo="PLACA-01",
        cantidad=10,
        ubicacion_origen_codigo="ALM-CENTRAL",
        ubicacion_destino_codigo="FURGO-01",
    )
    assert mov.ubicacion_origen_codigo == "ALM-CENTRAL"
    assert mov.ubicacion_destino_codigo == "FURGO-01"
    assert mov.obra_codigo is None


@pytest.mark.parametrize("cantidad_invalida", [0, -1, -50, True, False])
def test_movimiento_rechaza_cantidad_no_positiva(cantidad_invalida: int) -> None:
    with pytest.raises(MovimientoInvalidoError, match="cantidad"):
        Movimiento(
            tipo=TipoMovimiento.ENTRADA,
            articulo_codigo="PLACA-01",
            cantidad=cantidad_invalida,
            ubicacion_destino_codigo="ALM-CENTRAL",
        )


def test_entrada_sin_destino_falla() -> None:
    with pytest.raises(MovimientoInvalidoError):
        Movimiento(
            tipo=TipoMovimiento.ENTRADA,
            articulo_codigo="PLACA-01",
            cantidad=5,
        )


def test_entrada_con_origen_u_obra_falla() -> None:
    with pytest.raises(MovimientoInvalidoError):
        Movimiento(
            tipo=TipoMovimiento.ENTRADA,
            articulo_codigo="PLACA-01",
            cantidad=5,
            ubicacion_origen_codigo="FURGO-01",
            ubicacion_destino_codigo="ALM-CENTRAL",
        )
    with pytest.raises(MovimientoInvalidoError):
        Movimiento(
            tipo=TipoMovimiento.ENTRADA,
            articulo_codigo="PLACA-01",
            cantidad=5,
            ubicacion_destino_codigo="ALM-CENTRAL",
            obra_codigo="OBRA-2026-01",
        )


def test_salida_sin_origen_o_sin_obra_falla() -> None:
    with pytest.raises(MovimientoInvalidoError):
        Movimiento(
            tipo=TipoMovimiento.SALIDA,
            articulo_codigo="PLACA-01",
            cantidad=5,
            ubicacion_origen_codigo="FURGO-01",
        )
    with pytest.raises(MovimientoInvalidoError):
        Movimiento(
            tipo=TipoMovimiento.SALIDA,
            articulo_codigo="PLACA-01",
            cantidad=5,
            obra_codigo="OBRA-2026-01",
        )


def test_salida_con_destino_falla() -> None:
    with pytest.raises(MovimientoInvalidoError):
        Movimiento(
            tipo=TipoMovimiento.SALIDA,
            articulo_codigo="PLACA-01",
            cantidad=5,
            ubicacion_origen_codigo="FURGO-01",
            ubicacion_destino_codigo="ALM-CENTRAL",
            obra_codigo="OBRA-2026-01",
        )


def test_traspaso_requiere_origen_y_destino_distintos_y_sin_obra() -> None:
    with pytest.raises(MovimientoInvalidoError):
        Movimiento(
            tipo=TipoMovimiento.TRASPASO,
            articulo_codigo="PLACA-01",
            cantidad=5,
            ubicacion_origen_codigo="FURGO-01",
            ubicacion_destino_codigo="FURGO-01",
        )
    with pytest.raises(MovimientoInvalidoError):
        Movimiento(
            tipo=TipoMovimiento.TRASPASO,
            articulo_codigo="PLACA-01",
            cantidad=5,
            ubicacion_origen_codigo="ALM-CENTRAL",
            ubicacion_destino_codigo="FURGO-01",
            obra_codigo="OBRA-2026-01",
        )
    with pytest.raises(MovimientoInvalidoError):
        Movimiento(
            tipo=TipoMovimiento.TRASPASO,
            articulo_codigo="PLACA-01",
            cantidad=5,
            ubicacion_origen_codigo="ALM-CENTRAL",
        )
