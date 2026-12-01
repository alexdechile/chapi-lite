# chapi-lite

Réplica MVP de [Chapi](https://chapi.cl): plataforma chilena de compliance y verificación de antecedentes (KYC/KYB) por RUT.

## Estructura

- `src/` — motor de checks, grafo de vínculos, scoring, workflows, API.
- `data/` — datos de prueba, reportes, exports.
- `docs/` — blueprint técnico y esquema de datos.

## Fases del MVP (estimado)

1. **Check por RUT** (~3 sem): ingest de fuentes + normalización + PDF.
2. **Vínculos** (~4 sem): mallas familiares y societarias (grafo).
3. **Operación** (~3 sem): alertas, workflows de aprobación, auditoría.
4. **API/MCP** (~2 sem): REST + webhooks + integraciones (Buk/Talana/Rex+).

## Stack sugerido

FastAPI · PostgreSQL · Neo4j · Keycloak · Next.js · LangChain/LlamaIndex · WeasyPrint.

## Legal

Ley 21.595 (delitos económicos) · Ley 20.393 · Ley 19.628 (protección de datos).