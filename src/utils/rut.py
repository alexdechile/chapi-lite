"""Validación y normalización de RUT chileno (Módulo 11) y sanitización de rutas."""

import re

_RUT_RE = re.compile(r"^(\d{1,9})-([0-9K])$")
_SAFE_FILENAME_RE = re.compile(r"[^A-Za-z0-9_-]+")


def normalize_rut(rut: str) -> str:
    """Normaliza un RUT al formato sin puntos y con guion (ej: 12345678-K)."""
    cleaned = re.sub(r"[\s.]", "", rut.strip().upper())
    if "-" not in cleaned and len(cleaned) >= 2:
        cleaned = f"{cleaned[:-1]}-{cleaned[-1]}"
    return cleaned


def compute_dv(body: str) -> str:
    """Calcula el dígito verificador chileno usando Módulo 11."""
    reversed_digits = map(int, reversed(body))
    factors = [2, 3, 4, 5, 6, 7]
    total = sum(d * factors[i % len(factors)] for i, d in enumerate(reversed_digits))
    rem = 11 - (total % 11)
    if rem == 11:
        return "0"
    if rem == 10:
        return "K"
    return str(rem)


def is_valid_rut(rut: str) -> bool:
    """Retorna True si el RUT tiene formato válido y dígito verificador correcto."""
    norm = normalize_rut(rut)
    m = _RUT_RE.match(norm)
    if not m:
        return False
    body, dv = m.group(1), m.group(2)
    return compute_dv(body) == dv


def validate_rut(rut: str) -> str:
    """Valida y retorna el RUT normalizado, o lanza ValueError."""
    norm = normalize_rut(rut)
    if not is_valid_rut(norm):
        raise ValueError(f"RUT inválido: {rut!r}")
    return norm


def sanitize_filename_part(value: str) -> str:
    """Sanitiza un fragmento de nombre de archivo para evitar path traversal."""
    sanitized = _SAFE_FILENAME_RE.sub("_", value).strip("_")
    return sanitized or "unknown"
