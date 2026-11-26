# Diario de aprendizaje — Sesión 1: Base del proyecto, Python y Arquitectura Hexagonal

> Guía de referencia rápida escrita para repasar en cualquier momento qué construimos hoy, por qué se hace así y cuál es su paralelo en Java + Spring Boot.

---

## 1. Qué hemos construido hoy

1. Estructura profesional de proyecto Python con **`src/` layout** y **arquitectura hexagonal** (`domain`, `application`, `ports`, `adapters/inbound`, `adapters/outbound`).
2. Configuración moderna con **`uv`**, **`pyproject.toml`**, **`Ruff`** (linter + formateador) y **`pytest`** (tests).
3. Documentación inicial de trabajo: `GEMINI.md`, plantilla de ADRs (`docs/adr/0000-plantilla.md`) y primera spec SDD (`docs/specs/001-base-y-articulo.md`).
4. Adaptador HTTP mínimo con **FastAPI** + **Pydantic**: endpoint `GET /health` y su test con `TestClient`.
5. Primera entidad de dominio pura: `Articulo` (`src/almacen/domain/articulo.py`) y su batería completa de tests unitarios.

---

## 2. Arquitectura Hexagonal: la regla de oro

```text
HTTP (FastAPI + Pydantic DTO)  ──▶  [Adaptador inbound]  ──▶  [Dominio puro (@dataclass)]
Telegram (futuro)              ──▶  [Adaptador inbound]  ──▶  [Dominio puro (@dataclass)]
```

- **¿Por qué NO usamos Pydantic en `domain/`?**
  - **Pydantic** (`BaseModel`) se usa en las **fronteras** del sistema (JSON de FastAPI, variables de entorno, respuestas estructuradas del LLM) → equivale a tus DTOs con Jackson / Bean Validation en Spring.
  - **`domain/`** usa solo Python estándar (`@dataclass`) → equivale a un POJO/`record` puro sin `@Entity` ni `@JsonProperty`. Así el negocio no depende de ningún framework ni librería externa.

---

## 3. Archivos clave del proyecto (vs Java / Angular)

| Archivo / Carpeta | Qué es | ¿Se sube a Git? | Equivalente que conoces |
|---|---|---|---|
| `pyproject.toml` | Dependencias, metadatos y configuración de Ruff y pytest | Sí | `pom.xml` / `package.json` |
| `uv.lock` | Versiones exactas bloqueadas de todas las librerías | Sí | `package-lock.json` |
| `.python-version` | Fija Python 3.12 para el proyecto | Sí | `.sdkmanrc` / `<java.version>` |
| `.venv/` | **Entorno virtual**: Python + librerías instaladas localmente | **NO** | `node_modules/` / `~/.m2` privado |
| `.env` | **Variables de entorno y secretos reales** (passwords, API keys) | **NUNCA** | `application-local.yml` con claves |
| `.env.example` | Plantilla de variables sin valores reales | Sí | Plantilla de configuración |
| `__init__.py` | Marca una carpeta como paquete importable en Python | Sí | `package com.empresa...;` |

> **Trampa clásica que ya dominas:** `.venv/` ≠ `.env`.
> - `.venv/` = librerías instaladas (*virtual environment*).
> - `.env` = secretos y configuración local (se crea haciendo `cp .env.example .env`).

---

## 4. Comandos esenciales de la Sesión 1

```bash
# Flujo al clonar el proyecto en un ordenador limpio
cp .env.example .env       # Crea tu archivo local de variables desde la plantilla
uv sync                    # Crea/actualiza .venv con las versiones exactas de uv.lock

# Día a día mientras programas
uv run pytest -v           # Ejecuta todos los tests (como `mvn test`)
uv run ruff check .        # Busca errores de estilo/bugs (como Checkstyle)
uv run ruff format .       # Formatea el código automáticamente (como Spotless)
uv run ruff format --check .  # Comprueba formato sin modificar archivos (ideal para CI)

# Arrancar la API en local (Swagger disponible en http://127.0.0.1:8000/docs)
uv run uvicorn almacen.adapters.inbound.api.main:app --reload
```

- **`uv sync`** instala/actualiza dependencias en `.venv/`.
- **`uv run <comando>`** ejecuta `<comando>` usando el Python y las librerías de `.venv/`.

---

## 5. Sintaxis de Python vista hoy (guía rápida para alguien de Java)

### 1. `@dataclass` (como un POJO con Lombok `@Data`)
```python
from dataclasses import dataclass


@dataclass
class Articulo:
    codigo: str
    stock_minimo: int = 0  # Los campos con valor por defecto van SIEMPRE al final
```
Genera automáticamente constructor (`__init__`), representación en texto (`__repr__`) e igualdad por valor (`__eq__`).

### 2. `self` y `__post_init__`
- En Python, `self` es el equivalente a `this`, pero se escribe explícitamente como primer parámetro de cada método de instancia.
- `__post_init__(self) -> None:` se ejecuta automáticamente justo después del constructor. Es el sitio estándar en una dataclass para **normalizar y validar invariantes**.

### 3. Type hints (`-> None`, `: str`, `: int`)
- Python es de **tipado dinámico**: las anotaciones de tipo ayudan a tu IDE, a los linters y a FastAPI, pero **Python NO las comprueba automáticamente en tiempo de ejecución** (salvo que uses Pydantic o compruebes con `isinstance`).

### 4. Strings y valores "falsy"
```python
self.codigo = self.codigo.strip().upper()  # quita espacios externos y pasa a MAYÚSCULAS
if not self.codigo:  # True si el string está vacío ""
    raise ArticuloInvalidoError("El código no puede estar vacío.")
```
- `raise MiError("...")` equivale a `throw new MiError("...")`.

### 5. Trampa famosa de Python: `bool` hereda de `int`
En Python, `isinstance(True, int)` devuelve `True` (porque `True == 1` y `False == 0`).
Por eso, cuando validamos un entero estricto en tiempo de ejecución, comprobamos primero que **no sea `bool`**:
```python
if isinstance(valor, bool) or not isinstance(valor, int) or valor < 0:
    raise ArticuloInvalidoError("...")
```

### 6. Helpers: función de módulo vs `@staticmethod` vs `self` (explicado paso a paso)

Cuando vienes de Java, estás acostumbrado a que **todo viva dentro de una `class`** y a que `this` sea implícito. En Python funciona distinto y conviene tener clarísimas las **3 opciones**:

#### Opción A — Método de instancia (con `self`) → equivalente a un método normal en Java
```python
class Articulo:
    def esta_bajo_minimo(self, stock_actual: int) -> bool:
        return stock_actual <= self.stock_minimo
```
- Aquí **necesitamos `self`** porque leemos un atributo del objeto (`self.stock_minimo`).
- Cuando escribes `placa.esta_bajo_minimo(5)`, Python lo traduce por debajo a:
  `Articulo.esta_bajo_minimo(placa, 5)` → `placa` se inyecta automáticamente en el primer parámetro (`self`) y `5` en `stock_actual`.
- **¿Por qué nos dio `TypeError: takes 2 positional arguments but 3 were given`?**
  Porque escribimos `def _validar(valor, nombre)` dentro de la clase (sin `self` y sin `@staticmethod`) y lo llamamos con `self._validar(10, "stock")`. Python inyectó `self` como primer argumento → le envió **3 argumentos** `(self, 10, "stock")` a una función que solo declaraba **2**.

#### Opción B — `@staticmethod` dentro de la clase → equivalente a `private static` en Java
```python
class Articulo:
    @staticmethod
    def _validar_entero_no_negativo(valor: int, nombre_campo: str) -> None:
        if isinstance(valor, bool) or not isinstance(valor, int) or valor < 0:
            raise ArticuloInvalidoError(f"El {nombre_campo} debe ser un entero mayor o igual a 0.")
```
- El decorador `@staticmethod` le dice a Python: *"No inyectes `self` automáticamente cuando llamen a este método"*.
- Úsalo cuando el helper **no usa `self`**, pero quieres tenerlo agrupado visualmente dentro de la clase.

#### Opción C — Función a nivel de módulo (fuera de la clase) → la forma más idiomática en Python
```python
# Sin indentación: vive directamente en el archivo articulo.py, fuera de `class Articulo`
def _validar_entero_no_negativo(valor: int, nombre_campo: str) -> None:
    if isinstance(valor, bool) or not isinstance(valor, int) or valor < 0:
        raise ArticuloInvalidoError(f"El {nombre_campo} debe ser un entero mayor o igual a 0.")
```
- En Python no hace falta meterlo todo en clases: cada archivo `.py` ya es un **módulo**.
- El guion bajo inicial (`_`) es la convención de Python para indicar **"privado de este módulo"** (Python no tiene palabra clave `private`).
- Al estar fuera de la clase, se llama sin `self.`: `_validar_entero_no_negativo(self.stock_minimo, "stock mínimo")`.
- **Regla práctica rápida:**
  - ¿Usa `self.algo`? → **Método de instancia (`self`)**.
  - ¿NO usa `self`? → **Función de módulo `_mi_helper(...)`** (o `@staticmethod` si prefieres dejarlo dentro de la clase; nunca ambos duplicados).
- **f-strings:** `f"El {nombre_campo} debe ser >= 0"` (equivalente moderno a `String.format(...)` en Java).

### 7. Decoradores (`@app.get(...)`, `@pytest.mark.parametrize(...)`)
Empiezan por `@` y envuelven una función o clase para añadirle comportamiento, muy parecido a las anotaciones (`@GetMapping`, `@ParameterizedTest`) de Java.

### 8. Tests con `pytest`
```python
# Comprobar que una línea lanza una excepción (como assertThrows en JUnit)
with pytest.raises(ArticuloInvalidoError, match="código"):
    Articulo(codigo="   ", nombre="Placa", unidad_medida="ud")


# Test parametrizado (como @ParameterizedTest en JUnit)
@pytest.mark.parametrize("codigo_invalido", ["", "   "])
def test_rechaza_codigo_vacio(codigo_invalido: str) -> None: ...
```

---

## 6. Gestión de contexto al trabajar con IA

- **1 sesión = 1 conversación nueva** para evitar saturar la ventana de contexto del modelo.
- La memoria del proyecto vive en el **repositorio** (`GEMINI.md`, `docs/specs/`, `docs/adr/`, `docs/diario/`), nunca solo en el chat.
- Si una sesión se alarga mucho, usar `/compact` para resumir el historial y liberar contexto.

---

## 7. Avance para la Sesión 2 (qué conviene conocer antes de empezar)

En la **Sesión 2** construiremos el modelo de datos completo del almacén (artículos, ubicaciones, obras y movimientos) con **SQLAlchemy + Alembic + PostgreSQL en Docker**. Esta es la sintaxis y los conceptos nuevos de Python que te vas a encontrar:

### 1. `StrEnum` (equivalente a `enum` en Java)
Para conjuntos cerrados de valores (por ejemplo, tipos de movimiento: entrada, salida, traspaso):
```python
from enum import StrEnum


class TipoMovimiento(StrEnum):
    ENTRADA = "entrada"
    SALIDA = "salida"
    TRASPASO = "traspaso"
```
Heredar de `StrEnum` (disponible desde Python 3.11) hace que cada valor sea a la vez un `Enum` seguro y un `str` normal (muy cómodo para JSON y base de datos).

### 2. Fechas con zona horaria (`datetime.now(UTC)`) y `field(default_factory=...)`
Equivalente a `Instant.now()` en Java. En Python 3.12 siempre guardamos fechas en UTC:
```python
from dataclasses import dataclass, field
from datetime import UTC, datetime


@dataclass
class Movimiento:
    cantidad: int
    fecha: datetime = field(default_factory=lambda: datetime.now(UTC))
```
> **Trampa clásica de Python:** nunca escribas `fecha: datetime = datetime.now(UTC)` directamente como valor por defecto en una dataclass, porque se calcularía **una sola vez al importar el archivo** y todos los movimientos tendrían la misma fecha. Con `field(default_factory=...)` le pasas una función que se ejecuta cada vez que creas un objeto nuevo.

### 3. `typing.Protocol` para los puertos (equivalente a `interface` en Java)
En `src/almacen/ports/` definiremos interfaces así:
```python
from typing import Protocol


class RepositorioArticulos(Protocol):
    def guardar(self, articulo: Articulo) -> None: ...
    def buscar_por_codigo(self, codigo: str) -> Articulo | None: ...
```
- `Articulo | None` significa "devuelve un `Articulo` o `None`" (como `Optional<Articulo>` en Java).
- `...` (*Ellipsis*) es la forma idiomática en Python de escribir un cuerpo vacío en interfaces/Protocols.
- A diferencia de Java, la clase que implementa el puerto **no necesita escribir `implements RepositorioArticulos`**: si tiene los mismos métodos con firmas compatibles, Python y los comprobadores de tipos la aceptan automáticamente (*tipado estructural*).

### 4. Context managers: `with ... as ...:` (equivalente a `try-with-resources` en Java)
Ya viste `with pytest.raises(...)`. En base de datos lo usaremos para abrir y cerrar sesiones automáticamente aunque haya un error:
```python
with Session(engine) as session:
    # operaciones con PostgreSQL
    session.commit()
# Al salir del bloque `with`, la conexión se cierra sola
```

### 5. SQLAlchemy 2.0 + Alembic vs JPA + Flyway
- **SQLAlchemy 2.0** es nuestro ORM (como Hibernate/JPA), pero mantendremos los **modelos de tabla** separados en `adapters/outbound/persistence/` para que `domain/` siga 100 % limpio de dependencias.
- **Alembic** gestiona las migraciones de esquema SQL versionadas (exactamente como **Flyway** o **Liquibase** en Spring).

### 6. Docker Compose para PostgreSQL en local
Usaremos un archivo `docker-compose.yml` para levantar una base de datos PostgreSQL aislada con un solo comando (`docker compose up -d`), sin ensuciar tu macOS instalando Postgres a mano.

