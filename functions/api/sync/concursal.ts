import type { AuthenticatedData, Env } from "../../_types.ts";
import { normalizeRut } from "../../domain/rut.ts";

interface ConcursalItemIn {
  id?: string;
  rut: string;
  nombre: string;
  tipo_procedimiento: string;
  rol?: string | null;
  tribunal?: string | null;
  fecha_publicacion?: string | null;
}

export const onRequestPost: PagesFunction<Env, never, AuthenticatedData> = async ({
  request,
  env,
  data,
}) => {
  const role = data.user?.role ?? "";
  if (role !== "sistema" && role !== "administrador") {
    return Response.json({ detail: "Permisos insuficientes" }, { status: 403 });
  }

  let items: ConcursalItemIn[] = [];
  let replaceAll = false;
  try {
    const body = (await request.json()) as {
      items?: ConcursalItemIn[];
      replace_all?: boolean;
    };
    items = Array.isArray(body.items) ? body.items : [];
    replaceAll = Boolean(body.replace_all);
  } catch {
    return Response.json({ detail: "JSON inválido" }, { status: 400 });
  }

  if (items.length > 500) {
    return Response.json(
      { detail: "Máximo 500 registros por lote" },
      { status: 422 }
    );
  }

  const nowIso = new Date().toISOString();
  const stmts: D1PreparedStatement[] = [];

  if (replaceAll) {
    stmts.push(env.DB.prepare(`DELETE FROM concursal_index`));
  }

  for (const item of items) {
    if (!item.rut || !item.nombre || !item.tipo_procedimiento) continue;
    const rut = normalizeRut(item.rut);
    const id =
      item.id?.trim() ||
      `${rut}:${item.rol ?? ""}:${item.tipo_procedimiento}`.slice(0, 120);

    stmts.push(
      env.DB.prepare(
        `INSERT INTO concursal_index
           (id, rut, nombre, tipo_procedimiento, rol, tribunal, fecha_publicacion, updated_at)
         VALUES (?, ?, ?, ?, ?, ?, ?, ?)
         ON CONFLICT(id) DO UPDATE SET
           nombre = excluded.nombre,
           tipo_procedimiento = excluded.tipo_procedimiento,
           rol = excluded.rol,
           tribunal = excluded.tribunal,
           fecha_publicacion = excluded.fecha_publicacion,
           updated_at = excluded.updated_at`
      ).bind(
        id,
        rut,
        item.nombre.trim(),
        item.tipo_procedimiento.trim(),
        item.rol ?? null,
        item.tribunal ?? null,
        item.fecha_publicacion ?? null,
        nowIso
      )
    );
  }

  if (stmts.length > 0) {
    await env.DB.batch(stmts);
  }

  return Response.json({
    ok: true,
    processed: stmts.length - (replaceAll ? 1 : 0),
    updated_at: nowIso,
  });
};
