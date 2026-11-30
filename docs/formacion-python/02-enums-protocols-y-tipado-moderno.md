# Formación Python 02 — Enums, `Protocol`, `match/case`, Fechas/UUID y Configuración

> Guía progresiva para desarrolladores que vienen de **Java + Spring Boot**.
> Cubre todo el bloque de Python moderno introducido en la Sesión 2 de **Almacén IA**.

---

## 1. Herencia de excepciones (y múltiples clases en un módulo)

En Java cada `public class` requiere su propio archivo `.java` y un constructor con `super(message)`.
En Python:
- Un solo módulo (`exceptions.py`) puede agrupar toda la jerarquía.
- Si una excepción no añade atributos nuevos, **hereda el constructor de `ValueError` automáticamente** (no hace falta escribir `__init__`).
- Capturar la clase padre (`except WarehouseDomainError:`) atrapa **cualquier subclase hija** por polimorfismo, igual que en Java.

```python
class WarehouseDomainError(ValueError):
    """Base error for any domain business rule violation."""


class InsufficientStockError(WarehouseDomainError):
    """Raised when available stock is lower than requested quantity."""
```

---

## 2. `StrEnum` (equivalente a `enum` de Java)

Disponible desde Python 3.11 en la librería estándar `enum`.

```python
from enum import StrEnum


class MovementType(StrEnum):
    IN = "in"
    OUT = "out"
    TRANSFER = "transfer"
```

- **Por qué `StrEnum` y no `Enum`:** cada miembro es a la vez un `Enum` seguro (`isinstance(x, MovementType)`) y un `str` estándar (`MovementType.IN == "in"`), lo que simplifica JSON, logs y PostgreSQL.
- **Trampa típica:** pasar el string `"in"` a pelo **no** pasa `isinstance("in", MovementType)` (devuelve `False`). Por eso validar con `isinstance` protege tu dominio frente a strings arbitrarios.

---

## 3. `match / case` y cláusulas de guarda

Introducido en Python 3.10. Equivale al `switch` moderno de Java, **sin necesidad de `break`**.

```python
match self.movement_type:
    case MovementType.IN:
        if self.destination_location_code is None:
            raise InvalidMovementError("An IN movement requires a destination location.")
    case MovementType.OUT:
        ...
    case MovementType.TRANSFER:
        ...
```

### Reglas de estilo clave dentro de condiciones
- **`None` siempre con `is` / `is not`** (nunca `== None` ni `!= None`).
- **Operadores lógicos en texto:** `and`, `or`, `not` (en lugar de `&&`, `||`, `!`).
- **Pertenencia con `in`:**
  ```python
  if movement.movement_type in {MovementType.OUT, MovementType.TRANSFER}:
      ...
  ```
  Mucho más limpio que repetir `a == X or a == Y`.

---

## 4. `field(default_factory=...)`, `datetime(UTC)` y `UUID`

En Python, los valores por defecto de una `@dataclass` se evalúan **una única vez al cargar el archivo**.

```python
from dataclasses import dataclass, field
from datetime import UTC, datetime
from uuid import UUID, uuid4


@dataclass
class Movement:
    quantity: int
    occurred_at: datetime = field(default_factory=lambda: datetime.now(UTC))
    id: UUID = field(default_factory=uuid4)
```

- **Trampa clásica (NO hacer):**
  - `id: UUID = uuid4()` → **todos** los objetos creados tendrían el **mismo** UUID.
  - `items: list[str] = []` → Python directamente lanza `ValueError` para evitar que todas las instancias compartan la misma lista mutable.
- **Solución siempre:** `field(default_factory=...)` pasando una función (sin paréntesis `uuid4`, o una `lambda` si necesita argumentos como `lambda: datetime.now(UTC)`).
- **Fechas en UTC:** `datetime.now(UTC)` equivale a `Instant.now()` en Java. Comprueba `dt.tzinfo is not None` para rechazar fechas *naive* (sin zona horaria).

---

## 5. `typing.Protocol` (interfaces por tipado estructural)

Equivalente a `interface` en Java, pero **sin `implements`**.

```python
from typing import Protocol


class ItemRepository(Protocol):
    def save(self, item: Item) -> None: ...
    def find_by_code(self, code: str) -> Item | None: ...
    def list_all(self) -> list[Item]: ...
```

| Concepto | Java | Python 3.12 |
|---|---|---|
| Interfaz | `public interface ItemRepository` | `class ItemRepository(Protocol):` |
| Método sin cuerpo | `;` | `...` (*Ellipsis*) |
| Opcional / Nullable | `Optional<Item>` / `@Nullable` | `Item \| None` |
| Implementación | `class InMemoryItemRepo implements ItemRepository` | `class InMemoryItemRepo:` (basta con tener los mismos métodos) |

Esta característica permite inyectar `InMemoryItemRepository` en tests unitarios y `SQLAlchemyItemRepository` en producción sin acoplar el dominio ni la aplicación a SQLAlchemy.

---

## 6. `pydantic-settings` (configuración desde `.env`)

Equivalente a `@ConfigurationProperties` + `application.yml` en Spring Boot:

```python
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_env: str = "development"
    database_url: str  # Sin default -> obligatorio (fail-fast al arrancar)
```

- Mapea `DATABASE_URL` → `database_url` automáticamente (case-insensitive).
- Las variables de entorno reales del sistema operativo siempre tienen prioridad sobre `.env` (ideal para Docker y Azure Container Apps).

---

## 7. Mini-ejercicios de repaso

1. **Detecta el bug:** ¿qué problema tiene esta dataclass?
   ```python
   @dataclass
   class Pedido:
       creado_en: datetime = datetime.now(UTC)
   ```
   *(Respuesta esperada: `datetime.now(UTC)` se evalúa al importar el archivo, no al instanciar cada `Pedido`; debe usar `field(default_factory=lambda: datetime.now(UTC))`).*

2. **Tipado estructural:** si creas `class FakeWorkSiteRepo:` sin heredar de `WorkSiteRepository`, ¿qué necesita tener para que `RecordMovement` la acepte?
   *(Respuesta esperada: los métodos `save`, `find_by_code` y `list_all` con firmas compatibles).*

3. **Dominio vs Aplicación:** quieres añadir una regla *"un artículo de tipo máquina de aire acondicionado debe llevar `serial_number` obligatorio en salidas"*. ¿La pondrías en `Movement.__post_init__` o en `RecordMovement.execute`? ¿Por qué?
   *(Pista: piensa si `Movement` conoce los datos del `Item` o si hay que consultarlo en `ItemRepository`).*
