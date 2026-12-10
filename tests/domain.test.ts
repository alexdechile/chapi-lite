import { describe, expect, it } from "vitest";
import { computeDv, isValidRut, normalizeRut, validateRut } from "../functions/domain/rut.ts";
import { computeScore, type CheckData, type SourceStatus } from "../functions/domain/scoring.ts";
import { extractToken, isPublic, syncTokenOk } from "../functions/_middleware.ts";
import type { Env } from "../functions/_types.ts";

describe("RUT chileno (Módulo 11)", () => {
  it("normaliza puntos, espacios y K minúscula", () => {
    expect(normalizeRut(" 12.345.678-5 ")).toBe("12345678-5");
    expect(normalizeRut("76.543.210k")).toBe("76543210-K");
  });

  it("valida dígito verificador correctamente", () => {
    expect(computeDv("12345678")).toBe("5");
    expect(computeDv("11111111")).toBe("1");
    expect(isValidRut("12.345.678-5")).toBe(true);
    expect(isValidRut("12345678-0")).toBe(false);
    expect(() => validateRut("12345678-9")).toThrow(/RUT inválido/);
  });
});

describe("Scoring de solvencia", () => {
  const baseData: CheckData = {
    procedimientos_concursales_count: 0,
    alertas_internas_count: 0,
    notas_internas_count: 0,
    concursales: [],
  };

  it("retorna unknown si ninguna fuente respondió ok", () => {
    const fuentes: SourceStatus[] = [
      { nombre: "pjud_ojv", status: "manual", detail: "F5", checked_at: "2026-12-09T00:00:00Z" },
    ];
    expect(computeScore(baseData, fuentes)).toEqual({ value: 0, label: "unknown" });
  });

  it("marca high con procedimiento concursal", () => {
    const fuentes: SourceStatus[] = [
      { nombre: "boletin_concursal_index", status: "ok", detail: "1", checked_at: "2026-12-09T00:00:00Z" },
    ];
    const score = computeScore(
      { ...baseData, procedimientos_concursales_count: 1 },
      fuentes
    );
    expect(score).toEqual({ value: 0.7, label: "high" });
  });

  it("marca medium con 1 alerta interna", () => {
    const fuentes: SourceStatus[] = [
      { nombre: "historial_interno", status: "ok", detail: "1", checked_at: "2026-12-09T00:00:00Z" },
    ];
    const score = computeScore({ ...baseData, alertas_internas_count: 1 }, fuentes);
    expect(score).toEqual({ value: 0.35, label: "medium" });
  });
});

describe("Middleware de autenticación y privacidad", () => {
  it("clasifica rutas públicas y privadas", () => {
    expect(isPublic("/")).toBe(true);
    expect(isPublic("/robots.txt")).toBe(true);
    expect(isPublic("/health")).toBe(true);
    expect(isPublic("/api/check")).toBe(false);
    expect(isPublic("/api/me")).toBe(false);
  });

  it("extrae token desde Bearer o cookie session", () => {
    const reqBearer = new Request("https://chap.comerza.cl/api/me", {
      headers: { Authorization: "Bearer tok-123" },
    });
    expect(extractToken(reqBearer)).toBe("tok-123");

    const reqCookie = new Request("https://chap.comerza.cl/api/me", {
      headers: { Cookie: "other=1; session=abc-999" },
    });
    expect(extractToken(reqCookie)).toBe("abc-999");
  });

  it("valida X-Sync-Token solo en POST", () => {
    const env = { CHAPI_SYNC_TOKEN: "secreto-largo" } as Env;
    const okReq = new Request("https://chap.comerza.cl/api/sync/concursal", {
      method: "POST",
      headers: { "X-Sync-Token": "secreto-largo" },
    });
    const badReq = new Request("https://chap.comerza.cl/api/sync/concursal", {
      method: "POST",
      headers: { "X-Sync-Token": "otro" },
    });
    expect(syncTokenOk(okReq, env)).toBe(true);
    expect(syncTokenOk(badReq, env)).toBe(false);
  });
});
