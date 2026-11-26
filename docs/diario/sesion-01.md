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

### 6. Helpers: función de módulo vs `@staticmethod` vs `self`
- Si defines un `def helper(...)` **dentro** de una `class` sin `@staticmethod` y lo llamas con `self.helper(a, b)`, Python le pasa `self` automáticamente como 1.er argumento (`TypeError: takes 2 positional arguments but 3 were given`).
- Si el helper **no usa `self`**, tienes dos opciones limpias:
  - **Función de módulo** (fuera de la clase, con `_` delante por convención de "privado"): la forma más idiomática en Python.
  - **`@staticmethod`** dentro de la clase (equivalente a `private static` en Java).
- **f-strings:** `f"El {nombre_campo} debe ser >= 0"` (equivalente moderno a `String.format(...)`).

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
