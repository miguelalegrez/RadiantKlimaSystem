"""Tests del endpoint HTTP de salud.

Equivalente en Spring Boot:
- `TestClient(app)` ~ `MockMvc` (invoca la app FastAPI en memoria sin abrir puertos).
- `def test_...` ~ `@Test void ...()` en JUnit 5 (pytest detecta funciones `test_*`).
- `assert ...` ~ `assertEquals(...)` / `assertThat(...)`.
"""

from fastapi.testclient import TestClient

from almacen.adapters.inbound.api.main import app

client = TestClient(app)


def test_health_devuelve_200_y_estado_ok() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ok",
        "service": "almacen-ia",
    }
