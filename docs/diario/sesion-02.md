# Diario de aprendizaje — Sesión 2 (Parte 1): Dominio del almacén, Puertos, Casos de Uso, Docker y conexión PostgreSQL

> Guía de referencia rápida para repasar todo lo construido hoy, las decisiones de diseño, los conceptos nuevos de Python (vs Java/Spring Boot) y qué viene en la siguiente sesión.

---

## 1. Qué hemos construido hoy

1. **Especificación SDD (`docs/specs/002-modelo-datos-almacen.md`)** antes de escribir código, definiendo entidades, matriz de invariantes de movimientos, puertos, casos de uso y esquema relacional PostgreSQL.
2. **Decisión de idioma del código:** migramos todo el código (clases, métodos, atributos, excepciones, puertos y tests) a **inglés** manteniendo el paquete `almacen` y la documentación en español, evitando *Spanglish* (`Item`, `Location`, `WorkSite`, `Movement`).
3. **Dominio puro completo (`src/almacen/domain/`):**
   - `exceptions.py`: jerarquía común heredando de `WarehouseDomainError(ValueError)`.
   - `item.py`, `location.py` (`LocationType`), `work_site.py`, `movement.py` (`MovementType` + matriz de reglas `IN` / `OUT` / `TRANSFER`).
4. **Puertos (`src/almacen/ports/repositories.py`):** interfaces con `typing.Protocol` (`ItemRepository`, `LocationRepository`, `WorkSiteRepository`, `MovementRepository`).
5. **Primer caso de uso (`src/almacen/application/record_movement.py`):** `RecordMovement` con inyección de dependencias por constructor y **73 tests unitarios en verde** usando repositorios *fake* en memoria (sin tocar BD).
6. **Infraestructura local y conexión real a PostgreSQL:**
   - Dependencias añadidas con `uv add`: `sqlalchemy>=2.0`, `psycopg[binary]>=3.2`, `alembic>=1.14`, `pydantic-settings>=2.7`.
   - `docker-compose.yml` con PostgreSQL 16 + `pgvector` (`pgvector/pgvector:pg16`) y volumen persistente `pgdata`.
   - `src/almacen/config.py` con `pydantic-settings` leyendo `.env` (`DATABASE_URL`).
   - `src/almacen/adapters/outbound/persistence/database.py` con `Base(DeclarativeBase)`, `create_db_engine` y `create_session_factory`, probado con un `SELECT 1` real contra Docker.

---

## 2. Lecciones clave de arquitectura (vs Spring Boot)

### A. Modelo rico (Hexagonal/DDD) vs modelo anémico (CRUD tradicional)
- **Dominio (`__post_init__` y métodos de la entidad):** valida reglas que dependen **solo de los datos del propio objeto** (ej. código no vacío, `quantity > 0`, coherencia entre `movement_type`/origen/destino/obra). Así es imposible que exista un objeto corrupto en memoria, venga de FastAPI, Telegram o un importador de Sage.
- **Aplicación / Caso de uso (`RecordMovement.execute`):** valida reglas que requieren **consultar repositorios** (¿existe el artículo?, ¿está activa la obra?, ¿hay stock suficiente en origen?). Equivale a tu `@Service` de Spring Boot.
- **Matiz de negocio importante que descubriste hoy:** si quedan 5 placas y salen 5, la salida **se permite** (`available < movement.quantity`, no `<=`) porque el stock queda en `0` (válido, no negativo). El aviso de reposición es una alerta posterior usando `item.is_below_minimum(current_stock)`, no un error que bloquee el movimiento.

### B. Herencia de excepciones
```text
ValueError
 └── WarehouseDomainError
      ├── InvalidItemError / InvalidLocationError / InvalidWorkSiteError / InvalidMovementError
      ├── EntityNotFoundError
      ├── InactiveWorkSiteError
      └── InsufficientStockError
```
Igual que en Java (`catch (WarehouseDomainException e)`), un `except WarehouseDomainError:` captura **cualquier subclase hija** gracias a la herencia (*relación "es un"*). Además, en Python varias clases pueden vivir en el mismo archivo (`exceptions.py`) y no hace falta escribir constructores `super(message)` si no añades atributos nuevos.

### C. Mapa completo del stack de persistencia (sin misterio)
```text
Código Python (RecordMovement)
  └─► pydantic-settings     → Lee `.env` con tipos (≈ Spring @ConfigurationProperties)
  └─► SQLAlchemy 2.0 (ORM)  → Traduce objetos Python ↔ SQL (≈ JPA + Hibernate juntos)
  └─► psycopg (Driver)      → El "cable" de red que habla con Postgres (≈ driver JDBC)
  └─► PostgreSQL en Docker  → Servidor de BD real en contenedor aislado
  └─► Alembic (Migraciones) → "Git para tus tablas": crea/modifica tablas ordenadamente (≈ Flyway)
```
- **Regla de oro:** si añades una columna nueva a una entidad mañana, tocas **SQLAlchemy** (modelo ORM) y **Alembic** (nueva migración), nunca modificas tablas a mano dentro de Docker.

---

## 3. Sintaxis nueva de Python aprendida hoy

> Detalle completo y ejercicios en `docs/formacion-python/02-enums-protocols-y-tipado-moderno.md`.

1. **`self` y cuándo va dentro o fuera de la clase:**
   - **Dentro de la clase** (indentado 4 espacios) + **`self` al definirlo** → cuando lee atributos del objeto (`self.min_stock`). Al **llamarlo** (`item.is_below_minimum(5)`), Python inyecta `self` automáticamente.
   - **Fuera de la clase** (margen 0) + **sin `self`** + prefijo `_` → helper puro que solo depende de sus parámetros (equivale a `private static` en Java).
2. **`StrEnum`** (`LocationType`, `MovementType`): enum cerrado que además es `str` estándar.
3. **`field(default_factory=...)`**: para valores calculados en cada instancia (`datetime.now(UTC)` y `uuid4()`), evitando compartir el mismo valor entre objetos.
4. **`match / case`** (Python 3.10+): equivalente al `switch` moderno de Java (sin `break`), ideal para cláusulas de guarda por tipo de movimiento.
5. **Comparar `None` y pertenencia:** siempre `is None` / `is not None` (nunca `== None`), y operador `in` (`movement.movement_type in {MovementType.OUT, MovementType.TRANSFER}`).
6. **`typing.Protocol`**: interfaces por **tipado estructural** (el repositorio en memoria o SQLAlchemy no necesita escribir `implements`).
7. **SQLAlchemy 2.0 (`database.py`)**: `DeclarativeBase` (catálogo de tablas), `Engine` (pool de conexiones, ≈ `DataSource`) y `Session` (transacción, ≈ `EntityManager`).

---

## 4. Comandos esenciales de hoy

```bash
# Instalar dependencias nuevas
uv add "sqlalchemy>=2.0" "psycopg[binary]>=3.2" "alembic>=1.14" "pydantic-settings>=2.7"

# Levantar / comprobar / parar PostgreSQL en Docker
docker compose up -d
docker compose ps
docker compose down          # Para el contenedor SIN borrar datos del volumen pgdata

# Probar lectura de .env y conexión real SELECT 1 contra PostgreSQL
uv run python -c "from almacen.config import Settings; s = Settings(); print(s.app_name, s.database_url)"
uv run python -c "from sqlalchemy import text; from almacen.config import Settings; from almacen.adapters.outbound.persistence.database import create_db_engine; eng = create_db_engine(Settings().database_url); print(eng.connect().execute(text('SELECT 1')).scalar())"

# Tests y calidad
uv run pytest -v && uv run ruff check .
```

---

## 5. Avance para la próxima sesión (Sesión 2 — Parte 2: ORM, Alembic y Tests de Integración)

En la próxima sesión terminaremos la capa de persistencia real sobre PostgreSQL:
1. **Modelos ORM de SQLAlchemy 2.0 (`models.py`)**: aprenderás `Mapped[str]` y `mapped_column(String(64), primary_key=True)` para mapear las 4 tablas (`items`, `locations`, `work_sites`, `movements`) separadas del dominio.
2. **Alembic (`alembic init`, `alembic/env.py`, `alembic revision --autogenerate`, `alembic upgrade head`)**: generarás tu primera migración SQL versionada y crearás las tablas reales en PostgreSQL.
3. **Adaptadores repositorio SQLAlchemy (`repositories.py`)**: implementarás `SQLAlchemyItemRepository`, `SQLAlchemyLocationRepository`, `SQLAlchemyWorkSiteRepository` y `SQLAlchemyMovementRepository` (incluyendo la consulta `get_stock` con `select`, `func.sum` y `case`).
4. **Tests de integración con `pytest` fixtures**: probarás `RecordMovement` contra el PostgreSQL real de Docker con aislamiento automático por test.
