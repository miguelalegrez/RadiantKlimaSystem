# Spec 002: Modelo de datos del almacén, puertos, casos de uso y persistencia PostgreSQL

## 1. Objetivo

Completar el núcleo del modelo de datos del piloto de **Almacén IA** manteniendo una separación estricta de **arquitectura hexagonal**:
1. **Dominio puro (`src/almacen/domain/`)**: entidades `Ubicacion`, `Obra` y `Movimiento` (junto con `Articulo` de la Spec 001), enums cerrados (`TipoUbicacion`, `TipoMovimiento`) y excepciones de dominio.
2. **Puertos (`src/almacen/ports/`)**: interfaces con `typing.Protocol` para los repositorios de artículos, ubicaciones, obras y movimientos.
3. **Aplicación (`src/almacen/application/`)**: casos de uso `RegistrarMovimiento` y `ConsultarStock`.
4. **Adaptador de persistencia (`src/almacen/adapters/outbound/persistence/`)**: modelos ORM con SQLAlchemy 2.0, migración inicial con Alembic y repositorios sobre PostgreSQL en Docker.

---

## 2. Entidades de dominio (diseño provisional para el piloto)

> Todas las entidades de `domain/` son `@dataclass` en Python puro (cero dependencias de frameworks).
> Todas las excepciones de dominio heredarán de `AlmacenDomainError(ValueError)` para poder capturarlas de forma uniforme desde capas superiores.

### 2.1 `Ubicacion` (`src/almacen/domain/ubicacion.py`)

Representa un lugar físico controlado por la empresa donde existe stock (almacén central o furgoneta de un técnico).

- Enum `TipoUbicacion(StrEnum)`:
  - `ALMACEN = "almacen"`
  - `FURGONETA = "furgoneta"`

| Atributo | Tipo Python | Descripción | Regla de validación (invariante) |
|---|---|---|---|
| `codigo` | `str` | Código único (ej. `"ALM-CENTRAL"`, `"FURGO-01"`) | Obligatorio, no vacío ni solo espacios; normalizado con `.strip().upper()`. |
| `nombre` | `str` | Nombre legible (ej. `"Almacén Central"`, `"Furgoneta Juan"`) | Obligatorio, no vacío ni solo espacios; normalizado con `.strip()`. |
| `tipo` | `TipoUbicacion` | Tipo de ubicación | Debe ser una instancia válida de `TipoUbicacion`. |

### 2.2 `Obra` (`src/almacen/domain/obra.py`)

Representa una obra o proyecto de instalación al que se imputan las salidas de material.

| Atributo | Tipo Python | Descripción | Regla de validación (invariante) |
|---|---|---|---|
| `codigo` | `str` | Código único de obra (ej. `"OBRA-2026-01"`) | Obligatorio, no vacío ni solo espacios; normalizado con `.strip().upper()`. |
| `nombre` | `str` | Nombre descriptivo (ej. `"Vivienda Calle Mayor 14"`) | Obligatorio, no vacío ni solo espacios; normalizado con `.strip()`. |
| `activa` | `bool` | Si la obra admite nuevas salidas (por defecto `True`) | Debe ser `bool`. |

### 2.3 `Movimiento` (`src/almacen/domain/movimiento.py`)

Registro **inmutable** de cada entrada, salida o traspaso de stock. El stock actual de cualquier artículo en cualquier ubicación se calcula como la agregación de sus movimientos (modelo *ledger* / libro mayor).

- Enum `TipoMovimiento(StrEnum)`:
  - `ENTRADA = "entrada"`
  - `SALIDA = "salida"`
  - `TRASPASO = "traspaso"`

| Atributo | Tipo Python | Descripción | Regla de validación (invariante) |
|---|---|---|---|
| `tipo` | `TipoMovimiento` | Tipo de movimiento | Debe ser una instancia válida de `TipoMovimiento`. |
| `articulo_codigo` | `str` | Código del artículo movido | Obligatorio, no vacío; normalizado `.strip().upper()`. |
| `cantidad` | `int` | Unidades movidas | Entero estricto (`not isinstance(x, bool)`) y **mayor que 0** (`> 0`). |
| `ubicacion_origen_codigo` | `str \| None` | Ubicación desde la que sale el material | Según tabla de matriz de reglas abajo. Si viene texto, se normaliza `.strip().upper()` (si es vacío tras `.strip()`, error). |
| `ubicacion_destino_codigo` | `str \| None` | Ubicación a la que entra el material | Según tabla de matriz de reglas abajo. Si viene texto, se normaliza `.strip().upper()`. |
| `obra_codigo` | `str \| None` | Obra a la que se imputa el consumo | Según tabla de matriz de reglas abajo. Si viene texto, se normaliza `.strip().upper()`. |
| `numero_serie` | `str \| None` | Número de serie (ej. máquina de aire acondicionado) | Opcional (`None` por defecto). Si se indica, se limpia con `.strip()`; si queda vacío, pasa a `None`. |
| `notas` | `str \| None` | Observaciones libres | Opcional (`None` por defecto). Si se indica, se limpia con `.strip()`; si queda vacío, pasa a `None`. |
| `fecha` | `datetime` | Instante UTC del movimiento | Por defecto `datetime.now(UTC)` vía `field(default_factory=...)`. Debe llevar zona horaria (`tzinfo is not None`). |
| `id` | `UUID` | Identificador único del movimiento | Por defecto `uuid4()` vía `field(default_factory=uuid4)`. |

#### Matriz de invariantes por `TipoMovimiento`

| Tipo | `ubicacion_origen_codigo` | `ubicacion_destino_codigo` | `obra_codigo` | Regla extra |
|---|---|---|---|---|
| `ENTRADA` | Debe ser `None` | **Obligatorio** | Debe ser `None` | — |
| `SALIDA` | **Obligatorio** | Debe ser `None` | **Obligatorio** | — |
| `TRASPASO` | **Obligatorio** | **Obligatorio** | Debe ser `None` | `origen != destino` |

---

## 3. Puertos (`src/almacen/ports/repositories.py`)

Definidos con `typing.Protocol`:

- `RepositorioArticulos`:
  - `guardar(articulo: Articulo) -> None`
  - `buscar_por_codigo(codigo: str) -> Articulo | None`
  - `listar_todos() -> list[Articulo]`
- `RepositorioUbicaciones`:
  - `guardar(ubicacion: Ubicacion) -> None`
  - `buscar_por_codigo(codigo: str) -> Ubicacion | None`
  - `listar_todas() -> list[Ubicacion]`
- `RepositorioObras`:
  - `guardar(obra: Obra) -> None`
  - `buscar_por_codigo(codigo: str) -> Obra | None`
  - `listar_todas() -> list[Obra]`
- `RepositorioMovimientos`:
  - `guardar(movimiento: Movimiento) -> None`
  - `obtener_stock(articulo_codigo: str, ubicacion_codigo: str) -> int`
  - `listar_por_articulo(articulo_codigo: str) -> list[Movimiento]`

---

## 4. Casos de uso (`src/almacen/application/`)

### 4.1 `RegistrarMovimiento`
Recibe un `Movimiento` ya validado en sus invariantes locales y aplica las reglas de negocio que requieren consultar el estado persistido:
1. Comprueba que `movimiento.articulo_codigo` existe en `RepositorioArticulos`; si no, lanza `EntidadNoEncontradaError`.
2. Si `ubicacion_origen_codigo` no es `None`, comprueba que existe en `RepositorioUbicaciones`.
3. Si `ubicacion_destino_codigo` no es `None`, comprueba que existe en `RepositorioUbicaciones`.
4. Si `obra_codigo` no es `None`, comprueba que existe en `RepositorioObras` **y que `obra.activa` es `True`** (si no está activa, lanza `ObraInactivaError`).
5. Si el movimiento es `SALIDA` o `TRASPASO`, consulta `obtener_stock(articulo_codigo, ubicacion_origen_codigo)` y comprueba que `stock_disponible >= movimiento.cantidad`; si no alcanza, lanza `StockInsuficienteError`.
6. Persiste el movimiento mediante `RepositorioMovimientos.guardar(movimiento)` y lo devuelve.

### 4.2 `ConsultarStock`
- `por_articulo_y_ubicacion(articulo_codigo: str, ubicacion_codigo: str) -> int`:
  - Valida que existan tanto el artículo como la ubicación y devuelve el stock actual (`int`).

---

## 5. Esquema relacional en PostgreSQL (Alembic + SQLAlchemy 2.0)

Tablas en `adapters/outbound/persistence/models.py`:

- `articulos`: `codigo` (PK, `VARCHAR(64)`), `nombre` (`VARCHAR(200)`), `unidad_medida` (`VARCHAR(32)`), `stock_minimo` (`INTEGER`, default `0`).
- `ubicaciones`: `codigo` (PK, `VARCHAR(64)`), `nombre` (`VARCHAR(200)`), `tipo` (`VARCHAR(32)`).
- `obras`: `codigo` (PK, `VARCHAR(64)`), `nombre` (`VARCHAR(200)`), `activa` (`BOOLEAN`, default `true`).
- `movimientos`:
  - `id` (PK, `UUID`)
  - `tipo` (`VARCHAR(32)`, not null)
  - `articulo_codigo` (FK -> `articulos.codigo`, not null, indexado)
  - `cantidad` (`INTEGER`, not null)
  - `ubicacion_origen_codigo` (FK -> `ubicaciones.codigo`, nullable, indexado)
  - `ubicacion_destino_codigo` (FK -> `ubicaciones.codigo`, nullable, indexado)
  - `obra_codigo` (FK -> `obras.codigo`, nullable, indexado)
  - `numero_serie` (`VARCHAR(128)`, nullable, indexado)
  - `notas` (`TEXT`, nullable)
  - `fecha` (`TIMESTAMP WITH TIME ZONE`, not null, indexado)

---

## 6. Datos de negocio pendientes (`[PENDIENTE]`)

Los siguientes aspectos **NO** se inventan ahora y se ajustarán cuando los confirme la empresa:
- `[PENDIENTE]` Si existen más tipos de ubicación aparte de almacén y furgoneta (ej. subalmacenes, consigna de proveedor).
- `[PENDIENTE]` Campos adicionales de `Obra` (dirección, cliente, técnico responsable, código de obra en Sage).
- `[PENDIENTE]` Reglas exactas de `numero_serie` y garantías (si será obligatorio en ciertas familias de artículos y qué fechas de garantía se registran).
- `[PENDIENTE]` Si se permiten ajustes manuales de inventario (`TipoMovimiento.AJUSTE`) o devoluciones de obra a almacén.
- `[PENDIENTE]` Versión y mecanismo de sincronización con Sage.
