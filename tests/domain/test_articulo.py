"""Tests unitarios de la entidad de dominio `Articulo`.

Conceptos de pytest usados aquí (con su equivalente en JUnit 5):
- Funciones `def test_...():` -> métodos `@Test void ...()`.
- `assert condicion` -> `assertEquals(...)` / `assertTrue(...)`.
- `with pytest.raises(MiError, match="..."):` -> `assertThrows(MiError.class, () -> ...)`.
- `@pytest.mark.parametrize(...)` -> `@ParameterizedTest` + `@ValueSource` / `@CsvSource`.
"""

import pytest

from almacen.domain.articulo import Articulo, ArticuloInvalidoError


def test_crear_articulo_valido_normaliza_campos() -> None:
    articulo = Articulo(
        codigo="  placa-tr-01  ",
        nombre="  Placa techo refrescante 120x60  ",
        unidad_medida="  UD  ",
        stock_minimo=10,
    )

    assert articulo.codigo == "PLACA-TR-01"
    assert articulo.nombre == "Placa techo refrescante 120x60"
    assert articulo.unidad_medida == "ud"
    assert articulo.stock_minimo == 10


def test_stock_minimo_por_defecto_es_cero() -> None:
    articulo = Articulo(
        codigo="COL-06",
        nombre="Colector 6 salidas",
        unidad_medida="ud",
    )

    assert articulo.stock_minimo == 0


@pytest.mark.parametrize("codigo_invalido", ["", "   ", "\t\n"])
def test_rechaza_codigo_vacio_o_espacios(codigo_invalido: str) -> None:
    with pytest.raises(ArticuloInvalidoError, match="código"):
        Articulo(
            codigo=codigo_invalido,
            nombre="Colector 6 salidas",
            unidad_medida="ud",
        )


@pytest.mark.parametrize("nombre_invalido", ["", "   ", "\n"])
def test_rechaza_nombre_vacio_o_espacios(nombre_invalido: str) -> None:
    with pytest.raises(ArticuloInvalidoError, match="nombre"):
        Articulo(
            codigo="COL-06",
            nombre=nombre_invalido,
            unidad_medida="ud",
        )


@pytest.mark.parametrize("unidad_invalida", ["", "   "])
def test_rechaza_unidad_medida_vacia_o_espacios(unidad_invalida: str) -> None:
    with pytest.raises(ArticuloInvalidoError, match="unidad de medida"):
        Articulo(
            codigo="COL-06",
            nombre="Colector 6 salidas",
            unidad_medida=unidad_invalida,
        )


@pytest.mark.parametrize("campo_invalido", [None, 123])
def test_rechaza_tipos_no_texto_en_campos_str(campo_invalido: object) -> None:
    with pytest.raises(ArticuloInvalidoError):
        Articulo(
            codigo=campo_invalido,  # type: ignore[arg-type]
            nombre="Colector 6 salidas",
            unidad_medida="ud",
        )

    with pytest.raises(ArticuloInvalidoError):
        Articulo(
            codigo="COL-06",
            nombre=campo_invalido,  # type: ignore[arg-type]
            unidad_medida="ud",
        )

    with pytest.raises(ArticuloInvalidoError):
        Articulo(
            codigo="COL-06",
            nombre="Colector 6 salidas",
            unidad_medida=campo_invalido,  # type: ignore[arg-type]
        )


@pytest.mark.parametrize("stock_invalido", [-1, -100, True, False, 1.5, "10"])
def test_rechaza_stock_minimo_invalido(stock_invalido: object) -> None:
    with pytest.raises(ArticuloInvalidoError, match="stock mínimo"):
        Articulo(
            codigo="PLACA-TR-01",
            nombre="Placa techo refrescante",
            unidad_medida="ud",
            stock_minimo=stock_invalido,  # type: ignore[arg-type]
        )


@pytest.mark.parametrize(
    ("stock_minimo", "stock_actual", "esperado"),
    [
        (10, 0, True),  # muy por debajo del mínimo
        (10, 9, True),  # justo por debajo del mínimo
        (10, 10, True),  # igual al mínimo -> avisa
        (10, 11, False),  # por encima -> ok
        (0, 0, True),  # caso borde de la spec: sin stock con mínimo 0 -> avisa
        (0, 1, False),  # con mínimo 0 y 1 unidad -> ok
    ],
)
def test_esta_bajo_minimo(stock_minimo: int, stock_actual: int, esperado: bool) -> None:
    articulo = Articulo(
        codigo="PLACA-TR-01",
        nombre="Placa techo refrescante",
        unidad_medida="ud",
        stock_minimo=stock_minimo,
    )

    assert articulo.esta_bajo_minimo(stock_actual) is esperado


@pytest.mark.parametrize("stock_actual_invalido", [-1, -50, True, False, 2.5, "5"])
def test_esta_bajo_minimo_rechaza_stock_invalido(stock_actual_invalido: object) -> None:
    articulo = Articulo(
        codigo="PLACA-TR-01",
        nombre="Placa techo refrescante",
        unidad_medida="ud",
        stock_minimo=5,
    )

    with pytest.raises(ArticuloInvalidoError, match="stock actual"):
        articulo.esta_bajo_minimo(stock_actual_invalido)  # type: ignore[arg-type]
