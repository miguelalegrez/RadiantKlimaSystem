"""Entidad de dominio: Movimiento.

Registro inmutable de cada entrada, salida o traspaso de stock.
Spec: docs/specs/002-modelo-datos-almacen.md
"""

from dataclasses import dataclass, field
from datetime import UTC, datetime
from enum import StrEnum
from uuid import UUID, uuid4

from almacen.domain.excepciones import MovimientoInvalidoError


class TipoMovimiento(StrEnum):
    ENTRADA = "entrada"
    SALIDA = "salida"
    TRASPASO = "traspaso"


@dataclass
class Movimiento:
    """Representa un movimiento de material entre ubicaciones u obras."""

    tipo: TipoMovimiento
    articulo_codigo: str
    cantidad: int
    ubicacion_origen_codigo: str | None = None
    ubicacion_destino_codigo: str | None = None
    obra_codigo: str | None = None
    numero_serie: str | None = None
    notas: str | None = None
    fecha: datetime = field(default_factory=lambda: datetime.now(UTC))
    id: UUID = field(default_factory=uuid4)

    def __post_init__(self) -> None:
        if not isinstance(self.tipo, TipoMovimiento):
            raise MovimientoInvalidoError(
                "El tipo de movimiento debe ser una instancia válida de TipoMovimiento."
            )

        self.articulo_codigo = _validar_codigo_obligatorio(self.articulo_codigo, "artículo")
        _validar_entero_positivo(self.cantidad, "cantidad")

        self.ubicacion_origen_codigo = _normalizar_codigo_opcional(
            self.ubicacion_origen_codigo, "ubicación de origen"
        )
        self.ubicacion_destino_codigo = _normalizar_codigo_opcional(
            self.ubicacion_destino_codigo, "ubicación de destino"
        )
        self.obra_codigo = _normalizar_codigo_opcional(self.obra_codigo, "obra")

        self.numero_serie = _normalizar_texto_opcional(self.numero_serie, "número de serie")
        self.notas = _normalizar_texto_opcional(self.notas, "notas")

        if not isinstance(self.fecha, datetime) or self.fecha.tzinfo is None:
            raise MovimientoInvalidoError(
                "La fecha debe ser un datetime con zona horaria (ej. datetime.now(UTC))."
            )
        if not isinstance(self.id, UUID):
            raise MovimientoInvalidoError("El id del movimiento debe ser un UUID válido.")

        self._validar_reglas_por_tipo()

    def _validar_reglas_por_tipo(self) -> None:
        match self.tipo:
            case TipoMovimiento.ENTRADA:
                if self.ubicacion_destino_codigo is None:
                    raise MovimientoInvalidoError("Una entrada requiere ubicación de destino.")
                if self.ubicacion_origen_codigo is not None or self.obra_codigo is not None:
                    raise MovimientoInvalidoError(
                        "Una entrada no puede tener ubicación de origen ni obra."
                    )

            case TipoMovimiento.SALIDA:
                if self.ubicacion_origen_codigo is None:
                    raise MovimientoInvalidoError("Una salida requiere ubicación de origen.")
                if self.obra_codigo is None:
                    raise MovimientoInvalidoError("Una salida requiere obra.")
                if self.ubicacion_destino_codigo is not None:
                    raise MovimientoInvalidoError("Una salida no puede tener ubicación de destino.")

            case TipoMovimiento.TRASPASO:
                if self.ubicacion_origen_codigo is None:
                    raise MovimientoInvalidoError("Un traspaso requiere ubicación de origen.")
                if self.ubicacion_destino_codigo is None:
                    raise MovimientoInvalidoError("Un traspaso requiere ubicación de destino.")
                if self.ubicacion_origen_codigo == self.ubicacion_destino_codigo:
                    raise MovimientoInvalidoError(
                        "La ubicación de origen y destino no pueden ser la misma."
                    )
                if self.obra_codigo is not None:
                    raise MovimientoInvalidoError("Un traspaso no puede tener obra.")


def _validar_codigo_obligatorio(valor: str, nombre_campo: str) -> str:
    if not isinstance(valor, str):
        raise MovimientoInvalidoError(f"El código de '{nombre_campo}' debe ser texto.")
    limpio = valor.strip().upper()
    if not limpio:
        raise MovimientoInvalidoError(f"El código de '{nombre_campo}' no puede estar vacío.")
    return limpio


def _normalizar_codigo_opcional(valor: str | None, nombre_campo: str) -> str | None:
    if valor is None:
        return None
    if not isinstance(valor, str):
        raise MovimientoInvalidoError(f"El código de '{nombre_campo}' debe ser texto o None.")
    limpio = valor.strip().upper()
    if not limpio:
        raise MovimientoInvalidoError(
            f"El código de '{nombre_campo}' no puede ser una cadena vacía."
        )
    return limpio


def _normalizar_texto_opcional(valor: str | None, nombre_campo: str) -> str | None:
    if valor is None:
        return None
    if not isinstance(valor, str):
        raise MovimientoInvalidoError(f"El campo '{nombre_campo}' debe ser texto o None.")
    limpio = valor.strip()
    return limpio if limpio else None


def _validar_entero_positivo(valor: int, nombre_campo: str) -> None:
    if isinstance(valor, bool) or not isinstance(valor, int) or valor <= 0:
        raise MovimientoInvalidoError(f"La {nombre_campo} debe ser un entero mayor que 0.")
