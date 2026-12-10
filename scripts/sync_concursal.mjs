/**
 * Sincroniza el Registro Diario JSON oficial del Boletín Concursal (SUPERIR)
 * hacia `chap.comerza.cl/api/sync/concursal` (D1 `chapi-db`).
 *
 * Diseñado para correr en GitHub Actions (nube) sin sobrecargar equipos locales.
 * Deduplica por `(rut, rolCausa)` conservando la publicación más reciente
 * para respetar con holgura la cuota gratuita de escrituras diarias de Cloudflare D1.
 */

import { createWriteStream, createReadStream } from "node:fs";
import { rm } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { Readable } from "node:stream";
import { pipeline } from "node:stream/promises";

const BASE_URL = "https://www.boletinconcursal.cl/boletin";
const TARGET_URL = process.env.CHAPI_SYNC_URL || "https://chap.comerza.cl/api/sync/concursal";
const SYNC_TOKEN = process.env.CHAPI_SYNC_TOKEN || "";
const MAX_RECORDS = Number(process.env.MAX_RECORDS || 40000);
const BATCH_SIZE = 500;

if (!SYNC_TOKEN) {
  console.error("Falta CHAPI_SYNC_TOKEN");
  process.exit(1);
}

function normalizeRut(rut) {
  const cleaned = String(rut || "").trim().toUpperCase().replace(/[\s.]/g, "");
  if (!cleaned.includes("-") && cleaned.length >= 2) {
    return `${cleaned.slice(0, -1)}-${cleaned.slice(-1)}`;
  }
  return cleaned;
}

function parseDateIso(ddmmyyyy) {
  const m = /^(\d{2})\/(\d{2})\/(\d{4})$/.exec(String(ddmmyyyy || "").trim());
  if (!m) return "";
  return `${m[3]}-${m[2]}-${m[1]}`;
}

async function downloadBoletinJson(destPath) {
  const r1 = await fetch(`${BASE_URL}/procedimientos`, {
    headers: { "User-Agent": "chapi-lite-sync/1.0 (Comerza uso interno)" },
  });
  if (!r1.ok) throw new Error(`Error al abrir sesión SUPERIR: HTTP ${r1.status}`);
  const html = await r1.text();
  const csrfMatch = html.match(/name="_csrf"\s+value="([^"]+)"/);
  if (!csrfMatch) throw new Error("No se encontró token _csrf en SUPERIR");
  const csrf = csrfMatch[1];

  const setCookies = r1.headers.getSetCookie ? r1.headers.getSetCookie() : [];
  const cookieHeader = setCookies.map((c) => c.split(";")[0]).join("; ");

  console.log("Descargando getRegistroDiarioPublicacionJson desde SUPERIR...");
  const r2 = await fetch(`${BASE_URL}/getRegistroDiarioPublicacionJson`, {
    method: "POST",
    headers: {
      "User-Agent": "chapi-lite-sync/1.0 (Comerza uso interno)",
      "Content-Type": "application/x-www-form-urlencoded",
      Cookie: cookieHeader,
    },
    body: new URLSearchParams({ _csrf: csrf }),
  });
  if (!r2.ok || !r2.body) {
    throw new Error(`Error descargando JSON SUPERIR: HTTP ${r2.status}`);
  }

  await pipeline(Readable.fromWeb(r2.body), createWriteStream(destPath));
}

/**
 * Parser incremental liviano para un array JSON de objetos planos `[{...},{...}]`
 * sin cargar 284 MB completos en un solo string de V8.
 */
async function* iterateJsonObjects(filePath) {
  const stream = createReadStream(filePath, { encoding: "utf8", highWaterMark: 256 * 1024 });
  let depth = 0;
  let inString = false;
  let escape = false;
  let buf = "";

  for await (const chunk of stream) {
    for (let i = 0; i < chunk.length; i += 1) {
      const ch = chunk[i];
      if (depth === 0) {
        if (ch === "{") {
          depth = 1;
          buf = "{";
          inString = false;
          escape = false;
        }
        continue;
      }

      buf += ch;
      if (inString) {
        if (escape) {
          escape = false;
        } else if (ch === "\\") {
          escape = true;
        } else if (ch === '"') {
          inString = false;
        }
      } else {
        if (ch === '"') {
          inString = true;
        } else if (ch === "{") {
          depth += 1;
        } else if (ch === "}") {
          depth -= 1;
          if (depth === 0) {
            try {
              yield JSON.parse(buf);
            } catch {
              // Ignorar registro malformado aislado
            }
            buf = "";
          }
        }
      }
    }
  }
}

async function main() {
  const tmpFile = join(tmpdir(), `boletin_concursal_${Date.now()}.json`);
  try {
    await downloadBoletinJson(tmpFile);

    const byKey = new Map();
    let totalRaw = 0;

    for await (const rec of iterateJsonObjects(tmpFile)) {
      totalRaw += 1;
      const rut = normalizeRut(rec.rut);
      const nombre = String(rec.deudorNombre || "").trim();
      const tipo = String(rec.tipoProcedimiento || "").trim();
      const rol = String(rec.rolCausa || "").trim();
      if (!rut || !nombre || !tipo) continue;

      const fechaIso = parseDateIso(rec.fechaPublicacion);
      const key = `${rut}:${rol || tipo}`.slice(0, 120);
      const prev = byKey.get(key);
      if (!prev || fechaIso > prev.fecha_publicacion) {
        byKey.set(key, {
          id: key,
          rut,
          nombre,
          tipo_procedimiento: tipo,
          rol: rol || null,
          tribunal: String(rec.tribunal || "").trim() || null,
          fecha_publicacion: fechaIso || null,
        });
      }
    }

    const unique = Array.from(byKey.values());
    unique.sort((a, b) => (b.fecha_publicacion || "").localeCompare(a.fecha_publicacion || ""));
    const selected = unique.slice(0, MAX_RECORDS);

    console.log(
      `Leídos ${totalRaw} registros crudos -> ${unique.length} procedimientos únicos -> subiendo ${selected.length} más recientes.`
    );

    let uploaded = 0;
    for (let i = 0; i < selected.length; i += BATCH_SIZE) {
      const batch = selected.slice(i, i + BATCH_SIZE);
      const resp = await fetch(TARGET_URL, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-Sync-Token": SYNC_TOKEN,
        },
        body: JSON.stringify({ items: batch }),
      });
      if (!resp.ok) {
        const errText = await resp.text();
        throw new Error(`Error subiendo lote ${i / BATCH_SIZE + 1}: HTTP ${resp.status} ${errText}`);
      }
      uploaded += batch.length;
      if ((i / BATCH_SIZE) % 10 === 0 || uploaded === selected.length) {
        console.log(`Progreso D1: ${uploaded}/${selected.length}`);
      }
    }

    console.log(`Sincronización completa: ${uploaded} procedimientos en chapi-db.`);
  } finally {
    await rm(tmpFile, { force: true });
  }
}

main().catch((err) => {
  console.error(err);
  process.exit(1);
});
