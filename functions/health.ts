import type { Env } from "./_types.ts";

export const onRequestGet: PagesFunction<Env> = async () => {
  return Response.json({ status: "ok", app: "chapi-lite" });
};
