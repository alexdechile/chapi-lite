/** Validación y normalización de RUT chileno (Módulo 11). */

const RUT_RE = /^(\d{1,9})-([0-9K])$/;

export function normalizeRut(rut: string): string {
  const cleaned = rut.trim().toUpperCase().replace(/[\s.]/g, "");
  if (!cleaned.includes("-") && cleaned.length >= 2) {
    return `${cleaned.slice(0, -1)}-${cleaned.slice(-1)}`;
  }
  return cleaned;
}

export function computeDv(body: string): string {
  const factors = [2, 3, 4, 5, 6, 7];
  let total = 0;
  for (let i = 0; i < body.length; i += 1) {
    const digit = Number(body[body.length - 1 - i]);
    total += digit * factors[i % factors.length];
  }
  const rem = 11 - (total % 11);
  if (rem === 11) return "0";
  if (rem === 10) return "K";
  return String(rem);
}

export function isValidRut(rut: string): boolean {
  const norm = normalizeRut(rut);
  const match = RUT_RE.exec(norm);
  if (!match) return false;
  const [, body, dv] = match;
  return computeDv(body) === dv;
}

export function validateRut(rut: string): string {
  const norm = normalizeRut(rut);
  if (!isValidRut(norm)) {
    throw new Error(`RUT inválido: ${rut}`);
  }
  return norm;
}
