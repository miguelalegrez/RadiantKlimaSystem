# Spec 001: Base del proyecto, endpoint de salud y entidad `Articulo`

## 1. Objetivo

Establecer el esqueleto hexagonal del proyecto **Almacén IA** en Python 3.12 con `uv`, FastAPI, Pydantic, `pytest` y `Ruff`, incorporando:
1. Un endpoint HTTP mínimo (`GET /health`) para verificar que el adaptador de entrada API funciona.
2. La primera entidad de dominio pura (`Articulo`) con sus invariantes básicas y tests unitarios.

## 2. Contrato del endpoint `GET /health`

- **Ruta:** `GET /health`
- **Código HTTP:** `200 OK`
- **Cuerpo JSON:**
  ```json
  {
    "status": "ok",
    "service": "almacen-ia"
  }
  ```

## 3. Entidad de dominio `Articulo` (diseño provisional para el piloto)

Representa un tipo de material que la empresa almacena y mueve entre almacén central, furgonetas y obras (p. ej. placas de techo refrescante, colectores, máquinas de aire acondicionado).

### Atributos provisionales

| Atributo | Tipo Python | Descripción | Regla de validación (invariante) |
|---|---|---|---|
| `codigo` | `str` | Código interno único del artículo (ej. `"PLACA-TR-01"`) | Obligatorio, no vacío ni solo espacios; se normaliza quitando espacios externos y pasando a mayúsculas. |
| `nombre` | `str` | Nombre descriptivo (ej. `"Placa techo refrescante 120x60"`) | Obligatorio, no vacío ni solo espacios; se limpian espacios externos. |
| `unidad_medida` | `str` | Unidad en la que se cuenta (ej. `"ud"`, `"m"`, `"caja"`) | Obligatorio, no vacío ni solo espacios; se normaliza a minúsculas sin espacios externos. |
| `stock_minimo` | `int` | Umbral mínimo antes de lanzar aviso de reposición (por defecto `0`) | Debe ser un entero mayor o igual que `0` (`>= 0`). |

### Comportamiento de dominio inicial

- `esta_bajo_minimo(stock_actual: int) -> bool`:
  - Si `stock_actual < 0`, lanza `ArticuloInvalidoError`.
  - Devuelve `True` si `stock_actual <= self.stock_minimo`, y `False` en caso contrario. *(Nota: si `stock_minimo == 0` y `stock_actual == 0`, devuelve `True` indicando que no queda stock).*

### Error de validación

- Cualquier incumplimiento de las reglas anteriores debe lanzar `ArticuloInvalidoError` (subclase de `ValueError`) con un mensaje claro.

## 4. Datos de negocio pendientes (`[PENDIENTE]`)

Los siguientes campos **NO** se inventan ahora y se incorporarán cuando los confirme la empresa:
- `[PENDIENTE]` Código oficial / referencia de Sage y si coincide con `codigo`.
- `[PENDIENTE]` Catálogo cerrado de unidades de medida permitidas (para pasarlo a `Enum`).
- `[PENDIENTE]` Categorías/familias de material (p. ej. si requiere número de serie obligatorio en máquinas de aire).
- `[PENDIENTE]` Proveedores habituales y lotes mínimos de pedido.
