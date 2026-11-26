"""Punto de entrada del adaptador HTTP (FastAPI).

Equivalente en Spring Boot:
- `FastAPI(...)` ~ `@SpringBootApplication` (la instancia de la aplicación web).
- `HealthResponse(BaseModel)` ~ DTO de respuesta serializado a JSON por Jackson.
- `@app.get("/health", ...)` ~ `@GetMapping("/health")` en un `@RestController`.
"""

from fastapi import FastAPI
from pydantic import BaseModel

SERVICE_NAME = "almacen-ia"

app = FastAPI(
    title="Almacén IA",
    version="0.1.0",
    description="API de gestión de almacén para climatización y techos refrescantes.",
)


class HealthResponse(BaseModel):
    """DTO de respuesta del endpoint de salud (capa de adaptador, usa Pydantic)."""

    status: str
    service: str


@app.get("/health", response_model=HealthResponse)
def health_check() -> HealthResponse:
    """Comprueba que el servicio HTTP está vivo y respondiendo."""
    return HealthResponse(status="ok", service=SERVICE_NAME)
