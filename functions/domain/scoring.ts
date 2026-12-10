/** Motor de scoring de crédito y solvencia (uso interno Comerza). */

export type SourceStatusKind = "ok" | "error" | "no_disponible" | "manual";
export type ScoreLabel = "low" | "medium" | "high" | "unknown";
export type NoteKind = "pago_ok" | "atraso" | "cheque_protestado" | "nota";

export interface SourceStatus {
  nombre: string;
  status: SourceStatusKind;
  detail: string;
  url_manual?: string;
  checked_at: string;
}

export interface ConcursalRecord {
  id: string;
  rut: string;
  nombre: string;
  tipo_procedimiento: string;
  rol: string | null;
  tribunal: string | null;
  fecha_publicacion: string | null;
}

export interface InternalNote {
  id: string;
  rut: string;
  tipo: NoteKind;
  detalle: string;
  monto: number | null;
  created_by: string;
  created_at: string;
}

export interface CheckData {
  procedimientos_concursales_count: number;
  alertas_internas_count: number;
  notas_internas_count: number;
  concursales: ConcursalRecord[];
}

export interface Score {
  value: number;
  label: ScoreLabel;
}

export interface ScoringConfig {
  peso_concursal: number;
  peso_alerta_interna: number;
  techo_low: number;
  techo_medium: number;
}

export const DEFAULT_SCORING: ScoringConfig = {
  peso_concursal: 0.7,
  peso_alerta_interna: 0.35,
  techo_low: 0.33,
  techo_medium: 0.66,
};

export const MANUAL_LINKS: ReadonlyArray<{
  nombre: string;
  url_manual: string;
  detail: string;
}> = [
  {
    nombre: "pjud_ojv",
    url_manual: "https://oficinajudicialvirtual.pjud.cl/",
    detail: "Consulta manual de causas civiles/laborales (portal con anti-bot F5).",
  },
  {
    nombre: "boletin_concursal_web",
    url_manual: "https://www.boletinconcursal.cl/boletin/procedimientos",
    detail: "Verificación directa en SUPERIR (buscador web con reCAPTCHA).",
  },
  {
    nombre: "sii_situacion_tributaria",
    url_manual: "https://zeus.sii.cl/cvc/stc/stc.html",
    detail: "Inicio de actividades y giros vigentes (portal SII con CAPTCHA).",
  },
];

export function computeScore(
  data: CheckData,
  fuentes: SourceStatus[],
  cfg: ScoringConfig = DEFAULT_SCORING
): Score {
  if (!fuentes.some((f) => f.status === "ok")) {
    return { value: 0, label: "unknown" };
  }

  let raw = 0;
  raw += data.procedimientos_concursales_count * cfg.peso_concursal;
  raw += data.alertas_internas_count * cfg.peso_alerta_interna;

  const value = Math.round(Math.min(raw, 1) * 100) / 100;
  let label: ScoreLabel = "high";
  if (value <= cfg.techo_low) {
    label = "low";
  } else if (value <= cfg.techo_medium) {
    label = "medium";
  }

  return { value, label };
}
