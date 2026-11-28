"""Entidad de dominio: Ubicacion.

Representa un lugar físico controlado por la empresa donde existe stock
(almacén central o furgoneta de técnico).
Spec: docs/specs/002-modelo-datos-almacen.md
"""

from dataclasses import dataclass
from enum import StrEnum

from almacen.domain.excepciones import UbicacionInvalidaError


class TipoUbicacion(StrEnum):
    ALMACEN = "almacen"
    FURGONETA = "furgoneta"


@dataclass
class Ubicacion:
    codigo: str
    nombre: str
    tipo: TipoUbicacion

    def __post_init__(self) -> None:
        self.codigo = _validar_texto_no_vacio(self.codigo, "código").upper()
        self.nombre = _validar_texto_no_vacio(self.nombre, "nombre")
        if not isinstance(self.tipo, TipoUbicacion):
            raise UbicacionInvalidaError("El campo 'tipo' debe ser una instancia de TipoUbicacion.")


def _validar_texto_no_vacio(valor: str, nombre_campo: str) -> str:
    if not isinstance(valor, str):
        raise UbicacionInvalidaError(f"El campo '{nombre_campo}' debe ser una cadena de texto.")
    texto_limpio = valor.strip()
    if not texto_limpio:
        raise UbicacionInvalidaError(f"El campo '{nombre_campo}' no puede estar vacío.")
    return texto_limpio
