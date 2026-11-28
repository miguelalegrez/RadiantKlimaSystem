"""Entidad de dominio: Obra.

Representa una obra o proyecto de instalación al que se imputan salidas de material.
Spec: docs/specs/002-modelo-datos-almacen.md
"""

from dataclasses import dataclass

from almacen.domain.excepciones import ObraInvalidaError


@dataclass
class Obra:
    """Proyecto/obra de instalación (ej. OBRA-2026-01)."""

    codigo: str
    nombre: str
    activa: bool = True

    def __post_init__(self) -> None:
        self.codigo = _validar_texto_no_vacio(self.codigo, "código").upper()
        self.nombre = _validar_texto_no_vacio(self.nombre, "nombre")
        if not isinstance(self.activa, bool):
            raise ObraInvalidaError("El campo 'activa' debe ser un booleano.")


def _validar_texto_no_vacio(valor: str, nombre_campo: str) -> str:
    if not isinstance(valor, str):
        raise ObraInvalidaError(f"El campo '{nombre_campo}' debe ser una cadena de texto.")
    texto_limpio = valor.strip()
    if not texto_limpio:
        raise ObraInvalidaError(f"El campo '{nombre_campo}' no puede estar vacío.")
    return texto_limpio
