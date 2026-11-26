# Formación Python 01 — Fundamentos, funciones, clases y `@dataclass` (de Java a Python)

> **Nivel:** Inicial → Intermedio  
> **Objetivo:** Dominar las bases de Python moderno (3.12) traduciéndolas desde lo que ya conoces de **Java + Spring Boot**, entendiendo *por qué* Python se escribe así y evitando las trampas clásicas.

---

## 1. Filosofía básica: diferencias inmediatas con Java

| Concepto | Java | Python 3.12 |
|---|---|---|
| Bloques de código | Llaves `{ ... }` y `;` al final | **Indentación** (4 espacios) y `:` al abrir bloque |
| Nombres de variables/funciones | `camelCase` (`stockMinimo`) | **`snake_case`** (`stock_minimo`) |
| Nombres de clases | `PascalCase` (`Articulo`) | **`PascalCase`** (`Articulo`) |
| Constantes | `UPPER_SNAKE_CASE` (`MAX_STOCK`) | **`UPPER_SNAKE_CASE`** (`SERVICE_NAME`) |
| Nulo | `null` | **`None`** |
| Booleanos | `true` / `false` | **`True` / `False`** (con mayúscula inicial) |
| Operadores lógicos | `&&`, `\|\|`, `!` | **`and`**, **`or`**, **`not`** |
| Visibilidad (`private`) | Palabra clave `private` | Convención: guion bajo inicial (`_metodo_privado`) |
| Punto de entrada | Siempre dentro de una `class` | Un archivo `.py` ya es un módulo; no hace falta envolver todo en clases |

---

## 2. Tipado dinámico y *Type Hints* (anotaciones de tipo)

En Java el compilador **obliga** a declarar tipos y rechaza compilar si fallan.  
En Python el tipado es **dinámico y fuerte**:
- **Dinámico:** una variable no tiene tipo fijo en tiempo de compilación; el tipo lo tiene el *valor* en memoria.
- **Fuerte:** Python NO convierte silenciosamente `"5" + 3` (lanza `TypeError`, a diferencia de JavaScript).

Desde Python moderno, **siempre escribimos *type hints*** en firmas de funciones y atributos de clases:

```python
codigo: str = "PLACA-01"
cantidad: int = 20
precio: float = 14.5
activo: bool = True
observaciones: str | None = None  # Equivalente a Optional<String> en Java


def calcular_restante(stock_actual: int, salida: int) -> int:
    return stock_actual - salida
```

> **Muy importante (trampa nº 1 al venir de Java):**  
> Python **NO valida los type hints en tiempo de ejecución**. Si alguien llama a `calcular_restante("veinte", 5)`, Python ejecutará la función y fallará dentro al restar.  
> Los type hints sirven para:
> 1. Tu editor/IDE (autocompletado y avisos).
> 2. Herramientas de análisis estático y linters (`Ruff`, `mypy`).
> 3. Librerías que sí los leen en runtime, como **FastAPI** y **Pydantic**.
>
> Por eso en entidades de dominio puras (`domain/`), si quieres blindar una invariante, validas explícitamente con `isinstance(...)`.

---

## 3. Strings, `f-strings` y valores *truthy / falsy*

### Manipulación básica de strings
En Python los `str` son **inmutables** (igual que en Java): cada método devuelve un string nuevo.

```python
texto = "  placa-tr-01  "
limpio = texto.strip()  # "placa-tr-01" (quita espacios, \t y \n al inicio y final)
mayus = limpio.upper()  # "PLACA-TR-01"
minus = limpio.lower()  # "placa-tr-01"

# Encadenados (muy habitual):
codigo = "  placa-tr-01  ".strip().upper()  # "PLACA-TR-01"
```

### `f-strings` (interpolación de cadenas)
Equivalente moderno a `String.format(...)` en Java o template literals `` `${var}` `` en TypeScript/Angular:

```python
articulo = "Placa Pladur"
cantidad = 12
mensaje = f"Quedan {cantidad} unidades de {articulo}."
```

### Valores *truthy* y *falsy* (Python idiomático)
En condiciones `if`, Python considera **falsos (*falsy*)** automáticamente:
- `False`
- `None`
- `0` y `0.0`
- Cadenas vacías `""`
- Colecciones vacías: `[]` (lista), `{}` (diccionario), `()` (tupla), `set()`

Todo lo demás es **verdadero (*truthy*)**. Por eso en Python se escribe:

```python
# Idiomático en Python (bien):
if not codigo:
    raise ValueError("El código está vacío")

# Estilo Java innecesario (evitar):
if len(codigo) == 0:
    raise ValueError("El código está vacío")
```

> **Cuidado con `0` vs `None`:**  
> Como `0` es *falsy*, si una variable puede ser `0` o `None`, **nunca** uses `if not stock:` para comprobar `None` (porque `0` también entraría). Para `None`, usa siempre **`is None`** o **`is not None`**:
> ```python
> if stock_minimo is None:
>     ...
> ```

---

## 4. `isinstance` y la trampa famosa de `bool` vs `int`

`isinstance(objeto, Tipo)` equivale a `objeto instanceof Tipo` en Java:

```python
isinstance("hola", str)  # True
isinstance(42, int)  # True
isinstance(3.14, int)  # False
```

**Trampa clásica de Python:** en Python, `bool` es una **subclase de `int`** (`True == 1`, `False == 0`).

```python
isinstance(True, int)  # ¡True!
isinstance(False, int)  # ¡True!
```

Por eso, cuando necesitas asegurarte de que un valor es un entero real y **no** un booleano:

```python
if isinstance(valor, bool) or not isinstance(valor, int):
    raise ValueError("Debe ser un número entero.")
```

---

## 5. Excepciones: `raise`, `try / except` y excepciones propias

En Python **no existen *checked exceptions*** (no hay `throws MiExcepcion` en la firma del método).

| Java | Python |
|---|---|
| `throw new IllegalArgumentException("msg");` | `raise ValueError("msg")` |
| `try { ... } catch (MiError e) { ... } finally { ... }` | `try: ... except MiError as e: ... finally: ...` |
| `class MiError extends RuntimeException` | `class MiError(Exception):` (o `(ValueError):`) |

```python
class ArticuloInvalidoError(ValueError):
    """Error de dominio cuando un artículo incumple sus reglas."""


try:
    if cantidad < 0:
        raise ArticuloInvalidoError("La cantidad no puede ser negativa.")
except ArticuloInvalidoError as error:
    print(f"Error de validación: {error}")
```

*(Heredar de `ValueError` cuando el problema es un dato inválido es muy idiomático en Python).*

---

## 6. Módulos, paquetes e `import`

- **Módulo:** cualquier archivo `.py` (por ejemplo, `articulo.py`).
- **Paquete:** una carpeta que contiene un archivo `__init__.py` (como `src/almacen/domain/`).

Formas de importar:

```python
# 1. Importar un módulo completo
import math

resultado = math.sqrt(16)

# 2. Importar clases o funciones concretas (lo más habitual)
from dataclasses import dataclass

from almacen.domain.articulo import Articulo, ArticuloInvalidoError
```

**Regla de estilo:** los imports van siempre arriba del archivo, ordenados en 3 bloques (1. librería estándar, 2. librerías de terceros como `fastapi`/`pytest`, 3. tu propio proyecto `almacen.*`). `Ruff` te los ordena automáticamente.

---

## 7. Funciones, parámetros con valor por defecto y argumentos con nombre

```python
def crear_etiqueta(codigo: str, prefijo: str = "ALM") -> str:
    return f"{prefijo}-{codigo}"


# Llamada posicional (por orden)
crear_etiqueta("001")  # "ALM-001"
crear_etiqueta("001", "FURG")  # "FURG-001"

# Llamada con argumentos nombrados (keyword arguments — ¡una maravilla frente a Java!)
crear_etiqueta(codigo="001", prefijo="FURG")  # "FURG-001"
```

Los argumentos nombrados hacen el código súper legible cuando una función o constructor tiene varios parámetros (evitan el clásico patrón Builder de Java en el 90 % de los casos).

> **Regla obligatoria:** los parámetros con valor por defecto (`prefijo: str = "ALM"`) van **siempre después** de los parámetros obligatorios.

---

## 8. Clases, `self`, `@staticmethod` y funciones de módulo

Este es el punto que más choca al venir de Java. En Java todo vive en una clase y `this` es implícito. En Python:

1. **`self` es explícito:** siempre es el primer parámetro de cualquier método de instancia.
2. **No hace falta meterlo todo en clases:** los helpers puros suelen vivir como funciones privadas a nivel de módulo (`_mi_helper`).

### Comparativa de las 3 opciones

#### A. Método de instancia (con `self`) — cuando el método usa datos del objeto
```python
class Articulo:
    def __init__(self, codigo: str, stock_minimo: int = 0) -> None:
        self.codigo = codigo
        self.stock_minimo = stock_minimo

    def esta_bajo_minimo(self, stock_actual: int) -> bool:
        return stock_actual <= self.stock_minimo
```
Cuando ejecutas `placa.esta_bajo_minimo(5)`, Python inyecta `placa` automáticamente como primer argumento (`self`) y pasa `5` a `stock_actual`.

#### B. `@staticmethod` (dentro de la clase) — equivalente a `private static` en Java
```python
class Articulo:
    @staticmethod
    def _validar_entero_no_negativo(valor: int, campo: str) -> None:
        if isinstance(valor, bool) or not isinstance(valor, int) or valor < 0:
            raise ValueError(f"El {campo} debe ser >= 0.")
```
El decorador `@staticmethod` indica a Python: *"NO inyectes `self` al llamar a este método"*. Si lo olvidas y llamas `self._validar_entero_no_negativo(10, "stock")`, Python pasará **3 argumentos** `(self, 10, "stock")` y lanzará `TypeError`.

#### C. Función privada a nivel de módulo (fuera de la clase) — la más idiomática en Python
```python
def _validar_entero_no_negativo(valor: int, campo: str) -> None:
    if isinstance(valor, bool) or not isinstance(valor, int) or valor < 0:
        raise ValueError(f"El {campo} debe ser >= 0.")
```
- Se escribe sin indentación, fuera de `class Articulo`.
- El `_` inicial indica que es un helper interno del archivo.
- Se llama directamente sin `self.`: `_validar_entero_no_negativo(self.stock_minimo, "stock mínimo")`.

**Regla de oro:**
- ¿Lees o modificas `self.<algo>`? → **Método de instancia (`self`)**.
- ¿Es una función pura de apoyo que no usa `self`? → **Función de módulo `_helper(...)`** (o `@staticmethod` si quieres agruparla dentro de la clase; nunca duplicar ambas).

---

## 9. `@dataclass` y `__post_init__`

Escribir `__init__`, `__repr__` (`toString`) y `__eq__` (`equals`) a mano en cada entidad es repetitivo. En Java usas Lombok `@Data` o `record`; en Python usas `@dataclass` (de la librería estándar `dataclasses`):

```python
from dataclasses import dataclass


@dataclass
class Articulo:
    codigo: str
    nombre: str
    stock_minimo: int = 0

    def __post_init__(self) -> None:
        """Se ejecuta automáticamente UNA vez, justo al terminar __init__."""
        self.codigo = self.codigo.strip().upper()
        if not self.codigo:
            raise ValueError("El código no puede estar vacío.")
```

- **`__post_init__`** solo corre **al construir el objeto** (`Articulo(...)`), nunca cuando llamas después a otros métodos.
- **Inmutabilidad (`frozen=True`):** si escribes `@dataclass(frozen=True)`, el objeto no se puede modificar después de crearse (como un `record` en Java). Lo usaremos para *Value Objects*.
- **Comparación por valor:** dos instancias de una dataclass con los mismos atributos son iguales con `==` (`Articulo("A", "X") == Articulo("A", "X")` es `True`, a diferencia de clases normales donde `==` compara identidad en memoria).

---

## 10. Decoradores (`@algo`): qué son realmente

Un decorador (`@dataclass`, `@staticmethod`, `@app.get("/health")`, `@pytest.mark.parametrize(...)`) es una función que recibe tu clase o función y le añade comportamiento extra, de forma muy similar a las **anotaciones** (`@GetMapping`, `@Data`, `@ParameterizedTest`) de Java/Spring.

---

## 11. Mini-ejercicios para practicar por tu cuenta

No hace falta subirlos al proyecto; puedes probarlos en un archivo temporal o en `uv run python`:

1. **Verdad o falso en Python:** Antes de probarlo en consola, predice qué imprime cada línea y luego compruébalo con `uv run python`:
   - `bool("")`, `bool(" ")`, `bool(0)`, `bool(-1)`, `bool([])`, `bool([0])`
   - `isinstance(False, int)`
2. **`None` vs `0`:** Escribe una función `describir_stock(cantidad: int | None) -> str` que devuelva `"Sin datos"` si es `None`, `"Agotado"` si es `0`, y `f"Hay {cantidad} unidades"` si es `> 0`. *(Asegúrate de no caer en la trampa de `if not cantidad:`)*.
3. **Dataclass rápida:** Crea una `@dataclass` llamada `Ubicacion` con `codigo: str` (normalizado a mayúsculas sin espacios) y `es_furgoneta: bool = False`, y un método `etiqueta(self) -> str` que devuelva `"[FURGO] F-01"` si `es_furgoneta` es `True` o `"[ALMACÉN] CENTRAL"` si es `False`.
