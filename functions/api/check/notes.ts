import type { AuthenticatedData, Env } from "../../_types.ts";
import { validateRut } from "../../domain/rut.ts";
import type { NoteKind } from "../../domain/scoring.ts";

const VALID_TYPES: ReadonlySet<string> = new Set([
  "pago_ok",
  "atraso",
  "cheque_protestado",
  "nota",
]);

export const onRequestGet: PagesFunction<Env, never, AuthenticatedData> = async ({
  request,
  env,
}) => {
  const url = new URL(request.url);
  const rawRut = url.searchParams.get("rut") ?? "";

  let rut: string;
  try {
    rut = validateRut(rawRut);
  } catch (err) {
    return Response.json(
      { detail: err instanceof Error ? err.message : "RUT inválido" },
      { status: 422 }
    );
  }

  const { results } = await env.DB.prepare(
    `SELECT id, rut, tipo, detalle, monto, created_by, created_at
     FROM internal_notes
     WHERE rut = ?
     ORDER BY created_at DESC`
  )
    .bind(rut)
    .all();

  return Response.json({ rut, notes: results ?? [] });
};

export const onRequestPost: PagesFunction<Env, never, AuthenticatedData> = async ({
  request,
  env,
  data,
}) => {
  let rawRut = "";
  let tipo = "nota";
  let detalle = "";
  let monto: number | null = null;

  try {
    const body = (await request.json()) as Record<string, unknown>;
    rawRut = String(body["rut"] ?? "");
    tipo = String(body["tipo"] ?? "nota").trim();
    detalle = String(body["detalle"] ?? "").trim();
    if (body["monto"] !== undefined && body["monto"] !== null && body["monto"] !== "") {
      const parsed = Number(body["monto"]);
      if (!Number.isFinite(parsed) || parsed < 0) {
        return Response.json({ detail: "Monto inválido" }, { status: 422 });
      }
      monto = Math.round(parsed);
    }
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

  if (!VALID_TYPES.has(tipo)) {
    return Response.json({ detail: "Tipo de nota inválido" }, { status: 422 });
  }

  if (!detalle || detalle.length > 500) {
    return Response.json(
      { detail: "El detalle es obligatorio (máx. 500 caracteres)" },
      { status: 422 }
    );
  }

  const id = crypto.randomUUID().replace(/-/g, "").slice(0, 12);
  const nowIso = new Date().toISOString();
  const createdBy = data.user?.email ?? "desconocido";

  await env.DB.prepare(
    `INSERT INTO internal_notes (id, rut, tipo, detalle, monto, created_by, created_at)
     VALUES (?, ?, ?, ?, ?, ?, ?)`
  )
    .bind(id, rut, tipo as NoteKind, detalle, monto, createdBy, nowIso)
    .run();

  return Response.json({
    id,
    rut,
    tipo,
    detalle,
    monto,
    created_by: createdBy,
    created_at: nowIso,
  });
};
