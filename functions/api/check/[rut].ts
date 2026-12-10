import type { AuthenticatedData, Env } from "../../_types.ts";
import { validateRut } from "../../domain/rut.ts";

export const onRequestGet: PagesFunction<Env, "rut", AuthenticatedData> = async ({
  params,
  env,
}) => {
  let rut: string;
  try {
    rut = validateRut(String(params.rut ?? ""));
  } catch (err) {
    return Response.json(
      { detail: err instanceof Error ? err.message : "RUT inválido" },
      { status: 422 }
    );
  }

  const row = await env.DB.prepare(
    `SELECT id, rut, name, score_value, score_label, data_json, fuentes_json, created_by, created_at
     FROM checks
     WHERE rut = ?
     ORDER BY created_at DESC
     LIMIT 1`
  )
    .bind(rut)
    .first<{
      id: string;
      rut: string;
      name: string;
      score_value: number;
      score_label: string;
      data_json: string;
      fuentes_json: string;
      created_by: string;
      created_at: string;
    }>();

  if (!row) {
    return Response.json(
      { detail: "No hay checks guardados para ese RUT" },
      { status: 404 }
    );
  }

  return Response.json({
    id: row.id,
    rut: row.rut,
    name: row.name,
    score: { value: row.score_value, label: row.score_label },
    data: JSON.parse(row.data_json),
    fuentes: JSON.parse(row.fuentes_json),
    created_by: row.created_by,
    created_at: row.created_at,
  });
};
