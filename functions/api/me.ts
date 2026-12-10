import type { AuthenticatedData, Env } from "../_types.ts";

export const onRequestGet: PagesFunction<Env, never, AuthenticatedData> = async ({
  data,
}) => {
  return Response.json({ user: data.user });
};
