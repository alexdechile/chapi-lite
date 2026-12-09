"""Almacenamiento local JSON: checks, directorio nombre<->RUT y notas internas."""

import json
import unicodedata
from pathlib import Path
from threading import Lock

from src.utils.rut import normalize_rut

DEFAULT_PATH = Path("data") / "store.json"


def _norm(s: str) -> str:
    """Normaliza texto: minúsculas + sin acentos."""
    s = unicodedata.normalize("NFKD", s)
    s = s.encode("ascii", "ignore").decode("ascii")
    return s.strip().lower()


class StoreCorruptedError(RuntimeError):
    """Se lanza cuando store.json existe pero no puede parsearse."""


class Store:
    def __init__(self, path: Path | None = None) -> None:
        self.path = Path(path or DEFAULT_PATH)
        self._lock = Lock()
        self._data = self._load()

    def _empty(self) -> dict:
        return {"checks": {}, "people": {}, "notes": {}}

    def _load(self) -> dict:
        if not self.path.exists():
            return self._empty()
        try:
            raw = json.loads(self.path.read_text("utf-8"))
        except Exception as exc:
            raise StoreCorruptedError(
                f"No se pudo leer {self.path}: archivo JSON corrupto"
            ) from exc
        if not isinstance(raw, dict):
            raise StoreCorruptedError(f"Formato inválido en {self.path}")
        raw.setdefault("checks", {})
        raw.setdefault("people", {})
        raw.setdefault("notes", {})
        return raw

    def _save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self._data, ensure_ascii=False, indent=2), "utf-8")
        tmp.replace(self.path)

    # ---- checks ----
    def save_check(self, check: dict) -> None:
        rut = normalize_rut(check["rut"])
        with self._lock:
            self._data["checks"][rut] = check
            if check.get("name"):
                self._data["people"][rut] = check["name"]
            self._save()

    def get_check(self, rut: str) -> dict | None:
        norm_rut = normalize_rut(rut)
        with self._lock:
            return self._data["checks"].get(norm_rut)

    # ---- notas internas de crédito / proveedores ----
    def add_note(self, note: dict) -> None:
        rut = normalize_rut(note["rut"])
        with self._lock:
            self._data["notes"].setdefault(rut, []).append(note)
            self._save()

    def get_notes(self, rut: str) -> list[dict]:
        norm_rut = normalize_rut(rut)
        with self._lock:
            return list(self._data["notes"].get(norm_rut, []))

    # ---- people ----
    def add_person(self, rut: str, nombre: str) -> None:
        norm_rut = normalize_rut(rut)
        with self._lock:
            self._data["people"][norm_rut] = nombre
            self._save()

    def name_to_rut(self, nombre: str, page: int = 1, size: int = 20) -> dict:
        if page < 1:
            raise ValueError("page debe ser >= 1")
        if size < 1 or size > 100:
            raise ValueError("size debe estar entre 1 y 100")

        q = _norm(nombre)
        if not q:
            return {"results": [], "total": 0, "page": page, "size": size}

        with self._lock:
            matches = [
                {"rut": rut, "nombre": n}
                for rut, n in self._data["people"].items()
                if q in _norm(n)
            ]
        total = len(matches)
        start = (page - 1) * size
        return {
            "results": matches[start : start + size],
            "total": total,
            "page": page,
            "size": size,
        }

    def rut_to_name(self, rut: str) -> str | None:
        norm_rut = normalize_rut(rut)
        with self._lock:
            return self._data["people"].get(norm_rut)


store = Store()
