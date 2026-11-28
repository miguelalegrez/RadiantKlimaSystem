"""Excepciones de dominio de Almacén IA."""


class AlmacenDomainError(ValueError):
    """Error base para cualquier violación de reglas de negocio."""


class ArticuloInvalidoError(AlmacenDomainError):
    """Se lanza cuando un Articulo viola sus invariantes."""


class UbicacionInvalidaError(AlmacenDomainError):
    """Se lanza cuando una Ubicacion viola sus invariantes."""


class ObraInvalidaError(AlmacenDomainError):
    """Se lanza cuando una Obra viola sus invariantes."""


class MovimientoInvalidoError(AlmacenDomainError):
    """Se lanza cuando un Movimiento viola sus invariantes."""


class EntidadNoEncontradaError(AlmacenDomainError):
    """Se lanza cuando no se encuentra una entidad."""


class ObraInactivaError(AlmacenDomainError):
    """Se lanza cuando se intenta operar sobre una Obra inactiva."""


class StockInsuficienteError(AlmacenDomainError):
    """Se lanza cuando no hay suficiente stock para realizar una operación."""
