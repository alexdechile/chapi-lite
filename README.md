# chapi-lite (`chap.comerza.cl`)

Herramienta interna de Comerza para evaluar **crédito a clientes y solvencia de proveedores en Chile** por RUT, desplegada en **Cloudflare Pages** con SSO compartido desde `clau.comerza.cl` y bloqueada a buscadores (`robots.txt` + `X-Robots-Tag: noindex`).

## Despliegue en Cloudflare Pages (pasos únicos)

1. Crear base D1 aislada:
   ```bash
   npx wrangler d1 create chapi-db
   ```
   Pegar el `database_id` en `wrangler.toml` y aplicar la migración:
   ```bash
   npx wrangler d1 migrations apply chapi-db --remote
   ```
2. Conectar el repo `alexdechile/chapi-lite` en **Cloudflare Pages** (`pages_build_output_dir = web`, sin build command).
3. En **Settings → Functions → Bindings**:
   - KV: `COMERZA_KV` → mismo namespace de `comerza-agent`.
   - D1: `DB` → `chapi-db`.
   - Secret opcional para sync nocturno: `CHAPI_SYNC_TOKEN`.
4. En **Custom domains**: agregar `chap.comerza.cl`.

Ver historial y arquitectura en [alex.md](alex.md).
