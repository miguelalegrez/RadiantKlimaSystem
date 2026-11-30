# Spec 002: Modelo de datos del almacén, puertos, casos de uso y persistencia PostgreSQL

> **Convención de idioma:** Todo el código (módulos, clases, métodos, atributos, tests y nombres de tablas/columnas) se escribe en **inglés** manteniendo el paquete raíz `almacen`. La documentación y el análisis de negocio se escriben en **español**.

## 1. Objetivo

Completar el núcleo del modelo de datos del piloto de **Almacén IA** manteniendo una separación estricta de **arquitectura hexagonal**:
1. **Dominio puro (`src/almacen/domain/`)**: entidades `Item`, `Location`, `WorkSite` y `Movement`, enums cerrados (`LocationType`, `MovementType`) y excepciones (`exceptions.py`).
2. **Puertos (`src/almacen/ports/repositories.py`)**: interfaces con `typing.Protocol` (`ItemRepository`, `LocationRepository`, `WorkSiteRepository`, `MovementRepository`).
3. **Aplicación (`src/almacen/application/`)**: casos de uso `RecordMovement` y `GetStock`.
4. **Adaptador de persistencia (`src/almacen/adapters/outbound/persistence/`)**: modelos ORM con SQLAlchemy 2.0, migración inicial con Alembic y repositorios sobre PostgreSQL en Docker.

---

## 2. Entidades de dominio (diseño provisional para el piloto)

> Todas las entidades de `domain/` son `@dataclass` en Python puro (cero dependencias de frameworks).
> Todas las excepciones de dominio heredan de `WarehouseDomainError(ValueError)`.

### 2.1 `Location` (`src/almacen/domain/location.py`)

Representa un lugar físico controlado por la empresa donde existe stock (almacén central o furgoneta de un técnico).

- Enum `LocationType(StrEnum)`: `WAREHOUSE = "warehouse"`, `VAN = "van"`.

| Atributo | Tipo Python | Descripción | Regla de validación (invariante) |
|---|---|---|---|
| `code` | `str` | Código único (ej. `"WH-CENTRAL"`, `"VAN-01"`) | Obligatorio, no vacío; normalizado `.strip().upper()`. |
| `name` | `str` | Nombre legible (ej. `"Central Warehouse"`, `"Technician Van 1"`) | Obligatorio, no vacío; normalizado `.strip()`. |
| `location_type` | `LocationType` | Tipo de ubicación | Debe ser una instancia válida de `LocationType`. |

### 2.2 `WorkSite` (`src/almacen/domain/work_site.py`)

Representa una obra o proyecto de instalación al que se imputan las salidas de material.

| Atributo | Tipo Python | Descripción | Regla de validación (invariante) |
|---|---|---|---|
| `code` | `str` | Código único de obra (ej. `"SITE-2026-01"`) | Obligatorio, no vacío; normalizado `.strip().upper()`. |
| `name` | `str` | Nombre descriptivo | Obligatorio, no vacío; normalizado `.strip()`. |
| `active` | `bool` | Si la obra admite nuevas salidas (por defecto `True`) | Debe ser `bool`. |

### 2.3 `Movement` (`src/almacen/domain/movement.py`)

Registro **inmutable** de cada entrada, salida o traspaso de stock (modelo *ledger* / libro mayor).

- Enum `MovementType(StrEnum)`: `IN = "in"`, `OUT = "out"`, `TRANSFER = "transfer"`.

| Atributo | Tipo Python | Descripción | Regla de validación (invariante) |
|---|---|---|---|
| `movement_type` | `MovementType` | Tipo de movimiento | Instancia válida de `MovementType`. |
| `item_code` | `str` | Código del artículo | Obligatorio, no vacío; `.strip().upper()`. |
| `quantity` | `int` | Unidades movidas | Entero estricto (`not isinstance(x, bool)`) y `> 0`. |
| `source_location_code` | `str \| None` | Ubicación de origen | Según matriz inferior; si viene texto, `.strip().upper()`. |
| `destination_location_code` | `str \| None` | Ubicación de destino | Según matriz inferior; si viene texto, `.strip().upper()`. |
| `work_site_code` | `str \| None` | Obra a la que se imputa el consumo | Según matriz inferior; si viene texto, `.strip().upper()`. |
| `serial_number` | `str \| None` | Número de serie (ej. máquina de aire) | Opcional (`None` por defecto). |
| `notes` | `str \| None` | Observaciones libres | Opcional (`None` por defecto). |
| `occurred_at` | `datetime` | Instante UTC del movimiento | Por defecto `datetime.now(UTC)`; debe tener `tzinfo`. |
| `id` | `UUID` | Identificador único | Por defecto `uuid4()`. |

#### Matriz de invariantes por `MovementType`

| Tipo | `source_location_code` | `destination_location_code` | `work_site_code` | Regla extra |
|---|---|---|---|---|
| `IN` | Debe ser `None` | **Obligatorio** | Debe ser `None` | — |
| `OUT` | **Obligatorio** | Debe ser `None` | **Obligatorio** | — |
| `TRANSFER` | **Obligatorio** | **Obligatorio** | Debe ser `None` | `source != destination` |

---

## 3. Puertos (`src/almacen/ports/repositories.py`)

Definidos con `typing.Protocol`:

- `ItemRepository`: `save(item)`, `find_by_code(code) -> Item | None`, `list_all() -> list[Item]`
- `LocationRepository`: `save(location)`, `find_by_code(code) -> Location | None`, `list_all() -> list[Location]`
- `WorkSiteRepository`: `save(work_site)`, `find_by_code(code) -> WorkSite | None`, `list_all() -> list[WorkSite]`
- `MovementRepository`: `save(movement)`, `get_stock(item_code, location_code) -> int`, `list_by_item(item_code) -> list[Movement]`

---

## 4. Casos de uso (`src/almacen/application/`)

### 4.1 `RecordMovement`
Recibe un `Movement` ya validado en sus invariantes locales y aplica las reglas de negocio coordinadas:
1. Comprueba que `movement.item_code` existe en `ItemRepository`; si no, lanza `EntityNotFoundError`.
2. Si `source_location_code` no es `None`, comprueba que existe en `LocationRepository`.
3. Si `destination_location_code` no es `None`, comprueba que existe en `LocationRepository`.
4. Si `work_site_code` no es `None`, comprueba que existe en `WorkSiteRepository` **y que `work_site.active` es `True`** (si no, lanza `InactiveWorkSiteError`).
5. Si el movimiento es `OUT` o `TRANSFER`, consulta `get_stock(item_code, source_location_code)` y comprueba que `available_stock >= movement.quantity`; si no alcanza, lanza `InsufficientStockError`.
6. Persiste el movimiento mediante `MovementRepository.save(movement)` y lo devuelve.

### 4.2 `GetStock`
- `by_item_and_location(item_code: str, location_code: str) -> int`:
  - Valida que existan tanto el artículo como la ubicación y devuelve el stock actual (`int`).

---

## 5. Esquema relacional en PostgreSQL (Alembic + SQLAlchemy 2.0)

Tablas en `adapters/outbound/persistence/models.py`:

- `items`: `code` (PK, `VARCHAR(64)`), `name` (`VARCHAR(200)`), `unit_of_measure` (`VARCHAR(32)`), `min_stock` (`INTEGER`, default `0`).
- `locations`: `code` (PK, `VARCHAR(64)`), `name` (`VARCHAR(200)`), `location_type` (`VARCHAR(32)`).
- `work_sites`: `code` (PK, `VARCHAR(64)`), `name` (`VARCHAR(200)`), `active` (`BOOLEAN`, default `true`).
- `movements`:
  - `id` (PK, `UUID`)
  - `movement_type` (`VARCHAR(32)`, not null)
  - `item_code` (FK -> `items.code`, not null, indexed)
  - `quantity` (`INTEGER`, not null)
  - `source_location_code` (FK -> `locations.code`, nullable, indexed)
  - `destination_location_code` (FK -> `locations.code`, nullable, indexed)
  - `work_site_code` (FK -> `work_sites.code`, nullable, indexed)
  - `serial_number` (`VARCHAR(128)`, nullable, indexed)
  - `notes` (`TEXT`, nullable)
  - `occurred_at` (`TIMESTAMP WITH TIME ZONE`, not null, indexed)

---

## 6. Datos de negocio pendientes (`[PENDIENTE]`)

- `[PENDIENTE]` Si existen más tipos de ubicación aparte de almacén y furgoneta.
- `[PENDIENTE]` Campos adicionales de `WorkSite` (dirección, cliente, técnico responsable, código en Sage).
- `[PENDIENTE]` Reglas exactas de `serial_number` y garantías.
- `[PENDIENTE]` Si se permiten ajustes manuales de inventario (`ADJUSTMENT`) o devoluciones de obra a almacén.
- `[PENDIENTE]` Versión y mecanismo de sincronización con Sage.
