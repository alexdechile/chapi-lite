# chapi-lite

Herramienta interna en Python/FastAPI para evaluar **crédito a clientes y solvencia real de proveedores en Chile** por RUT.

## Endpoints actuales

- `GET /health` — estado del servicio.
- `POST /api/check` — ejecuta una evaluación (`{"rut": "12345678-5", "name": "Cliente SpA"}`), genera ficha PDF y persiste el resultado.
- `GET /api/check/{rut}` — consulta el último check guardado (solo lectura).
- `POST /api/check/notes` — registra una nota interna de crédito/pago (`pago_ok`, `atraso`, `cheque_protestado`, `nota`).
- `GET /api/check/{rut}/notes` — lista el historial interno del RUT.
- `POST /api/name-to-rut` / `POST /api/rut-to-name` — directorio local nombre ↔ RUT.

## Estructura

- `src/utils/rut.py` — normalización y validación Módulo 11 de RUT chileno.
- `src/sources/` — adaptadores de fuentes (`internal_notes`, `manual_links`, `pjud` desactivado por F5, `mock_source` opt-in con `CHAPI_USE_MOCK=1`).
- `src/scoring.py` — motor de scoring de solvencia con trazabilidad por fuente.
- `src/services/` — orquestación (`check_service`), PDF (`pdf_service`) y persistencia (`store`).
- `src/graph.py` — grafo de vínculos persona/empresa y detección de conflictos.
- `tests/` — suite de pruebas (`pytest`).

Ver estado detallado y próximos pasos en `alex.md`.
