import type { AuthenticatedData, Env } from "../../_types.ts";
import { validateRut } from "../../domain/rut.ts";
import {
  computeScore,
  MANUAL_LINKS,
  type CheckData,
  type ConcursalRecord,
  type SourceStatus,
} from "../../domain/scoring.ts";

const ALERT_TYPES = new Set(["atraso", "cheque_protestado"]);

export const onRequestGet: PagesFunction<Env, never, AuthenticatedData> = async ({
  env,
}) => {
  const { results } = await env.DB.prepare(
    `SELECT id, rut, name, score_value, score_label, created_by, created_at
     FROM checks
     ORDER BY created_at DESC
     LIMIT 20`
  ).all();

  return Response.json({ items: results ?? [] });
};

export const onRequestPost: PagesFunction<Env, never, AuthenticatedData> = async ({
  request,
  env,
  data,
}) => {
  let rawRut = "";
  let rawName = "";
  try {
    const body = (await request.json()) as Record<string, unknown>;
    rawRut = String(body["rut"] ?? "");
    rawName = String(body["name"] ?? "").trim();
  } catch {
    return Response.json({ detail: "JSON inválido" }, { status: 400 });
  }

  let rut: string;
  try {
    rut = validateRut(rawRut);
  } catch (err) {
    return Response.json(
      { detail: err instanceof Error ? err.message : "RUT inválido" },
      { status: 422 }
    );
  }

  if (!rawName || rawName.length > 200) {
    return Response.json(
      { detail: "El nombre o razón social es obligatorio (máx. 200 caracteres)" },
      { status: 422 }
    );
  }

  const nowIso = new Date().toISOString();

  // 1. Historial interno de crédito/proveedores
  const notesRes = await env.DB.prepare(
    `SELECT tipo FROM internal_notes WHERE rut = ?`
  )
    .bind(rut)
    .all<{ tipo: string }>();
  const notes = notesRes.results ?? [];
  const alertasCount = notes.filter((n) => ALERT_TYPES.has(n.tipo)).length;

  // 2. Índice local del Boletín Concursal (SUPERIR)
  const concursalTotalRow = await env.DB.prepare(
    `SELECT COUNT(*) AS total, MAX(updated_at) AS last_sync FROM concursal_index`
  ).first<{ total: number; last_sync: string | null }>();

  const concursalRes = await env.DB.prepare(
    `SELECT id, rut, nombre, tipo_procedimiento, rol, tribunal, fecha_publicacion
     FROM concursal_index
     WHERE rut = ?
     ORDER BY fecha_publicacion DESC`
  )
    .bind(rut)
    .all<ConcursalRecord>();
  const concursales = concursalRes.results ?? [];

  const fuentes: SourceStatus[] = [
    {
      nombre: "historial_interno",
      status: "ok",
      detail:
        notes.length > 0
          ? `${alertasCount} alerta(s) en ${notes.length} registro(s) internos`
          : "Sin historial interno previo",
      checked_at: nowIso,
    },
    concursalTotalRow && concursalTotalRow.total > 0
      ? {
          nombre: "boletin_concursal_index",
          status: "ok",
          detail:
            concursales.length > 0
              ? `${concursales.length} procedimiento(s) concursal(es) encontrado(s)`
              : `Sin coincidencias (índice actualizado: ${concursalTotalRow.last_sync ?? "N/D"})`,
          checked_at: nowIso,
        }
      : {
          nombre: "boletin_concursal_index",
          status: "no_disponible",
          detail: "Índice local aún sin sincronizar; usar verificación manual.",
          url_manual: "https://www.boletinconcursal.cl/boletin/procedimientos",
          checked_at: nowIso,
        },
    ...MANUAL_LINKS.map((link) => ({
      nombre: link.nombre,
      status: "manual" as const,
      detail: link.detail,
      url_manual: link.url_manual,
      checked_at: nowIso,
    })),
  ];

  const checkData: CheckData = {
    procedimientos_concursales_count: concursales.length,
    alertas_internas_count: alertasCount,
    notas_internas_count: notes.length,
    concursales,
  };

  const score = computeScore(checkData, fuentes);
  const id = crypto.randomUUID().replace(/-/g, "").slice(0, 12);
  const createdBy = data.user?.email ?? "desconocido";

  await env.DB.prepare(
    `INSERT INTO checks
       (id, rut, name, score_value, score_label, data_json, fuentes_json, created_by, created_at)
     VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)`
  )
    .bind(
      id,
      rut,
      rawName,
      score.value,
      score.label,
      JSON.stringify(checkData),
      JSON.stringify(fuentes),
      createdBy,
      nowIso
    )
    .run();

  return Response.json({
    id,
    rut,
    name: rawName,
    score,
    data: checkData,
    fuentes,
    created_by: createdBy,
    created_at: nowIso,
  });
};
