# chapi-lite

## Último Realizado
- **2026-12-09 — Reenfoque a crédito y solvencia (uso interno) + limpieza Fase 1:**
  - Revisión en frío y verificación real de fuentes públicas chilenas:
    - **PJUD OJV** bloquea consultas HTTP automáticas con anti-bot F5 (`window["bobcmn"]` / cookies `TS...`): quedó como enlace de verificación manual (y adaptador desactivado por defecto con detección correcta de bloqueo).
    - **Boletín Concursal (SUPERIR)** tiene buscador web con reCAPTCHA, pero **sí ofrece exportación diaria abierta en JSON** (`getRegistroDiarioPublicacionJson`, ~284 MB, `application/json`, sin CAPTCHA) — candidato principal para Fase 2 en SQLite local.
  - Se sacó `MockSource` de producción (solo opt-in con `CHAPI_USE_MOCK=1`) y se eliminó `SancionesSource` (OFAC/PEP).
  - Se agregó validador/normalizador de RUT chileno Módulo 11 ([src/utils/rut.py](src/utils/rut.py)).
  - Se agregó trazabilidad por fuente (`fuentes[]` con estado `ok`/`manual`/`no_disponible`/`error`) y score `"unknown"` cuando ninguna fuente automática respondió `ok`.
  - Se agregaron notas internas de crédito/proveedores (`POST /api/check/notes`, `GET /api/check/{rut}/notes`) integradas al scoring.
  - Se corrigieron endpoints (`POST /api/check` con body JSON, `GET /api/check/{rut}` solo lectura, UUID + timestamp UTC real, `def` síncrono), sanitización de rutas de PDF, validación de `Store` y `Graph.detect_conflicts`.
  - Se agregó suite `pytest` + CI en GitHub Actions (`.github/workflows/ci.yml`).

## ¿Qué hace esta App?
Herramienta **de uso interno** para evaluar **crédito a clientes y solvencia real de proveedores en Chile** a partir del RUT:
- Valida y normaliza RUTs chilenos (Módulo 11).
- Registra historial interno propio de comportamiento de pago (atrasos, cheques protestados, pagos OK, notas).
- Calcula un score de riesgo (`low` / `medium` / `high` / `unknown`) con estado explícito por fuente.
- Genera una ficha PDF interna con los indicadores y enlaces directos a portales con verificación manual (PJUD, Boletín Concursal, SII).
- Próxima fase planificada: indexación local (SQLite) del JSON público del **Boletín Concursal (SUPERIR)** y nómina oficial del **SII**.

## Stack Técnico
- **Backend / API:** Python 3.12 · FastAPI · Pydantic v2 · Uvicorn
- **Reportes PDF:** ReportLab
- **Persistencia MVP:** JSON local con lock (`data/store.json`, fuera de Git)
- **Calidad / CI:** `pytest` · `httpx` · `ruff` · GitHub Actions
