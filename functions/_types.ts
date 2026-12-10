export interface Env {
  COMERZA_KV: KVNamespace;
  DB: D1Database;
  CHAPI_SYNC_TOKEN?: string;
  LOGIN_URL?: string;
}

export interface SessionUser {
  email: string;
  role: string;
}

export interface AuthenticatedData extends Record<string, unknown> {
  user?: SessionUser;
}
