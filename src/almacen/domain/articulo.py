"""Entidad de dominio: Articulo.

Regla de arquitectura hexagonal:
- Este módulo pertenece a `domain/`. NO debe importar FastAPI, Pydantic, SQLAlchemy ni Telegram.
- Solo usamos la librería estándar de Python (`dataclasses`).

Consulta la especificación completa antes de escribir código:
-> docs/specs/001-base-y-articulo.md
"""

from dataclasses import dataclass


class ArticuloInvalidoError(ValueError):
    """Se lanza cuando se intenta crear o usar un Articulo violando sus invariantes de dominio."""


@dataclass
class Articulo:
    """Representa un artículo almacenable (placas, colectores, máquinas de aire, etc.).

    Equivalente en Java: una entidad de dominio pura (POJO / record) que valida sus
    invariantes en el constructor para impedir que existan objetos inválidos en memoria.
    """

    codigo: str
    nombre: str
    unidad_medida: str
    stock_minimo: int = 0

    def __post_init__(self) -> None:
        self.codigo = _validar_texto_no_vacio(self.codigo, "código").upper()
        self.nombre = _validar_texto_no_vacio(self.nombre, "nombre")
        self.unidad_medida = _validar_texto_no_vacio(self.unidad_medida, "unidad de medida").lower()
        _validar_entero_no_negativo(self.stock_minimo, "stock mínimo")

    def esta_bajo_minimo(self, stock_actual: int) -> bool:
        _validar_entero_no_negativo(stock_actual, "stock actual")
        return stock_actual <= self.stock_minimo


def _validar_texto_no_vacio(valor: str, nombre_campo: str) -> str:
    if not isinstance(valor, str):
        raise ArticuloInvalidoError(f"El campo '{nombre_campo}' debe ser una cadena de texto.")
    texto_limpio = valor.strip()
    if not texto_limpio:
        raise ArticuloInvalidoError(f"El campo '{nombre_campo}' no puede estar vacío.")
    return texto_limpio


def _validar_entero_no_negativo(valor: int, nombre_campo: str) -> None:
    if isinstance(valor, bool) or not isinstance(valor, int) or valor < 0:
        raise ArticuloInvalidoError(f"El {nombre_campo} debe ser un entero mayor o igual a 0.")
