# Almacén IA — RadiantKlimaSystem

Sistema de gestión de almacén asistido por IA para una empresa de instalación de **techos refrescantes** y **climatización / aire acondicionado**.

## Objetivo del piloto

Permitir al equipo interno gestionar el stock (almacén central y furgonetas) desde un bot de **Telegram** (texto o audio):
1. Salidas de material imputadas a obra.
2. Entradas de material.
3. Consultas de stock por almacén y furgoneta.
4. Avisos de stock mínimo con propuesta de pedido.
5. Seguimiento de números de serie y garantías de máquinas de aire acondicionado.

## Arquitectura

Arquitectura **hexagonal** en Python 3.12 (`src/` layout):

```text
src/almacen/
├── domain/          # Entidades y reglas de negocio puras (cero dependencias externas)
├── application/     # Casos de uso
├── ports/           # Interfaces / contratos (Protocol / ABC)
└── adapters/
    ├── inbound/     # API HTTP (FastAPI), bot de Telegram (futuro)
    └── outbound/    # Persistencia (SQLAlchemy), LLM, Sage (futuro)
```

Documentación en `docs/`:
- `docs/specs/` — Especificaciones SDD previas a cada módulo.
- `docs/adr/` — Architecture Decision Records.
- `docs/diario/` — Diario de aprendizaje por sesión.

## Arranque rápido en local

Requisitos: Python 3.12 (gestionado automáticamente por [`uv`](https://docs.astral.sh/uv/)) y Docker (a partir de la Sesión 2).

```bash
cp .env.example .env
uv sync
uv run pytest -v
```

### Comandos útiles

```bash
# Linter y formato
uv run ruff check .
uv run ruff format --check .

# Arrancar la API en local (Swagger en http://127.0.0.1:8000/docs)
uv run uvicorn almacen.adapters.inbound.api.main:app --reload
```
