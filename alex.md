# chapi-lite (`chap.comerza.cl`)

## Último Realizado
- **2026-12-09 — Migración completa a Cloudflare Pages (`chap.comerza.cl`) integrado al ecosistema Comerza:**
  - Se retiró el prototipo Python/FastAPI para mantener la app liviana y 100% serverless en Cloudflare Pages (mismo patrón que `comerza-agent`).
  - **Auth / SSO compartido sin duplicar OTP:** `functions/_middleware.ts` valida `session:<token>` contra el mismo `COMERZA_KV` de `clau.comerza.cl` (0 escrituras a KV). En `comerza-agent` se habilitó `Domain=.comerza.cl` en la cookie `session` para SSO automático entre `clau.comerza.cl` y `chap.comerza.cl`.
  - **Oculto a buscadores:** `web/robots.txt` (`Disallow: /`), header HTTP `X-Robots-Tag: noindex, nofollow, noarchive, nosnippet` en toda respuesta y `<meta name="robots" content="noindex, nofollow, noarchive, nosnippet">` en `index.html`.
  - **Base D1 propia (`chapi-db`):** migración `migrations/0001_init.sql` con `checks`, `internal_notes` y `concursal_index` (listo para sync nocturno del JSON abierto de SUPERIR vía `/api/sync/concursal` + `X-Sync-Token`).
  - **Frontend ligero (`web/`):** buscador/evaluador por RUT (Módulo 11), ficha imprimible a PDF (`@media print`), bitácora interna de pagos/atrasos/cheques protestados y enlaces manuales a PJUD/SUPERIR/SII.
  - **CI en GitHub Actions:** `tsc --noEmit` + `vitest run`.

## ¿Qué hace esta App?
Herramienta interna de Ferretería Comerza en **`chap.comerza.cl`** para evaluar **crédito a clientes y solvencia real de proveedores en Chile** a partir del RUT:
- Comparte usuarios, roles y sesión OTP/TOTP con `clau.comerza.cl`.
- Valida RUT chileno (Módulo 11), cruza historial interno de pago e índice local de procedimientos concursales (SUPERIR) y muestra enlaces directos a portales con CAPTCHA/anti-bot.
- Genera ficha limpia lista para imprimir/guardar como PDF desde el navegador.

## Stack Técnico
- **Runtime:** Cloudflare Pages + Pages Functions (TypeScript estricto)
- **Auth:** `COMERZA_KV` compartido con `comerza-agent` (solo lectura)
- **Datos:** Cloudflare D1 (`chapi-db`, SQLite serverless)
- **Frontend:** HTML + CSS + JS vanilla (sin bundler)
- **CI:** GitHub Actions (`tsc` + `vitest`)
