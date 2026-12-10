/**
 * Middleware global de chap.comerza.cl (Cloudflare Pages Functions).
 *
 * - Agrega `X-Robots-Tag: noindex, nofollow, noarchive, nosnippet` a TODA respuesta
 *   para mantener la herramienta ajena a buscadores.
 * - Valida la sesión OTP/TOTP compartida contra `COMERZA_KV` (`session:<token>`),
 *   exactamente con el mismo formato que `comerza-agent` (`clau.comerza.cl`).
 * - Permite el sync nocturno `/api/sync/concursal` solo con `X-Sync-Token` válido.
 */

import type { AuthenticatedData, Env } from "./_types.ts";

const AUTH_COOKIE_NAME = "session";
const ROBOTS_HEADER = "noindex, nofollow, noarchive, nosnippet";
const DEFAULT_LOGIN_URL = "https://clau.comerza.cl";

const PUBLIC_EXACT: ReadonlySet<string> = new Set([
  "/",
  "/index.html",
  "/app.js",
  "/styles.css",
  "/logo-comerza.png",
  "/icon.svg",
  "/robots.txt",
  "/favicon.ico",
  "/health",
]);

const SYNC_PATHS: ReadonlySet<string> = new Set([
  "/api/sync/concursal",
]);

export function isPublic(pathname: string): boolean {
  return PUBLIC_EXACT.has(pathname);
}

export function extractToken(request: Request): string | null {
  const auth = request.headers.get("Authorization") ?? "";
  if (auth.startsWith("Bearer ")) {
    const token = auth.slice(7).trim();
    if (token) return token;
  }

  const cookieHeader = request.headers.get("Cookie") ?? "";
  for (const part of cookieHeader.split(";")) {
    const [name, ...rest] = part.trim().split("=");
    if (name.trim() === AUTH_COOKIE_NAME) {
      const value = rest.join("=").trim();
      if (value) return value;
    }
  }
  return null;
}

export function syncTokenOk(request: Request, env: Env): boolean {
  if (request.method !== "POST") return false;
  const expected = String(env.CHAPI_SYNC_TOKEN ?? "").trim();
  if (!expected) return false;
  const provided = String(request.headers.get("X-Sync-Token") ?? "").trim();
  if (!provided || provided.length !== expected.length) return false;
  let diff = 0;
  for (let i = 0; i < expected.length; i += 1) {
    diff |= expected.charCodeAt(i) ^ provided.charCodeAt(i);
  }
  return diff === 0;
}

function withNoIndex(response: Response): Response {
  const headers = new Headers(response.headers);
  headers.set("X-Robots-Tag", ROBOTS_HEADER);
  headers.set("Referrer-Policy", "no-referrer");
  return new Response(response.body, {
    status: response.status,
    statusText: response.statusText,
    headers,
  });
}

interface SessionEntry {
  email: string;
  role: string;
  createdAt?: number;
}

export const onRequest: PagesFunction<Env, never, AuthenticatedData>[] = [
  async (ctx) => {
    const { pathname } = new URL(ctx.request.url);

    if (isPublic(pathname)) {
      return withNoIndex(await ctx.next());
    }

    if (SYNC_PATHS.has(pathname) && syncTokenOk(ctx.request, ctx.env)) {
      ctx.data.user = { email: "sync-nocturno@comerza.cl", role: "sistema" };
      return withNoIndex(await ctx.next());
    }

    const loginUrl = ctx.env.LOGIN_URL || DEFAULT_LOGIN_URL;
    const token = extractToken(ctx.request);
    if (!token) {
      return withNoIndex(
        Response.json(
          { detail: "No autenticado", login_url: loginUrl },
          {
            status: 401,
            headers: { "WWW-Authenticate": "Bearer" },
          }
        )
      );
    }

    const session = await ctx.env.COMERZA_KV.get<SessionEntry>(
      `session:${token}`,
      "json"
    );

    if (!session || !session.email) {
      return withNoIndex(
        Response.json(
          { detail: "Sesión expirada o inválida", login_url: loginUrl },
          {
            status: 401,
            headers: { "WWW-Authenticate": "Bearer" },
          }
        )
      );
    }

    ctx.data.user = {
      email: session.email,
      role: session.role || "operativo",
    };

    return withNoIndex(await ctx.next());
  },
];
