"""Almacenamiento local JSON: checks y directorio nombre<->RUT (MVP)."""

import json
import unicodedata
from pathlib import Path
from threading import Lock

DEFAULT_PATH = Path("data") / "store.json"

SEED_PEOPLE = [
    {"rut": "11111111-1", "nombre": "Ana María Pérez Soto"},
    {"rut": "11111111-2", "nombre": "Juan Carlos Pérez Soto"},
    {"rut": "22222222-2", "nombre": "Nombre Apellido"},
    {"rut": "33333333-3", "nombre": "María José González"},
    {"rut": "44444444-4", "nombre": "Pedro Pablo Ramírez"},
]


def _norm(s: str) -> str:
    """Normaliza: minúsculas + sin acentos (insensible a acentos)."""
    s = unicodedata.normalize("NFKD", s)
    s = s.encode("ascii", "ignore").decode("ascii")
    return s.strip().lower()


class Store:
    def __init__(self, path: Path | None = None) -> None:
        self.path = Path(path or DEFAULT_PATH)
        self._lock = Lock()
        self._data = self._load()

    def _load(self) -> dict:
        if self.path.exists():
            try:
                return json.loads(self.path.read_text("utf-8"))
            except Exception:
                pass
        return {
            "checks": {},
            "people": {p["rut"]: p["nombre"] for p in SEED_PEOPLE},
        }

    def _save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        tmp.write_text(json.dumps(self._data, ensure_ascii=False, indent=2), "utf-8")
        tmp.replace(self.path)

    # ---- checks ----
    def save_check(self, check: dict) -> None:
        with self._lock:
            self._data["checks"][check["rut"]] = check
            self._save()

    def get_check(self, rut: str) -> dict | None:
        with self._lock:
            return self._data["checks"].get(rut)

    # ---- people ----
    def add_person(self, rut: str, nombre: str) -> None:
        with self._lock:
            self._data["people"][rut] = nombre
            self._save()

    def name_to_rut(self, nombre: str, page: int = 1, size: int = 20) -> dict:
        q = _norm(nombre)
        with self._lock:
            matches = [
                {"rut": rut, "nombre": n}
                for rut, n in self._data["people"].items()
                if q in _norm(n)
            ]
        total = len(matches)
        start = max(page - 1, 0) * size
        return {
            "results": matches[start : start + size],
            "total": total,
            "page": page,
            "size": size,
        }

    def rut_to_name(self, rut: str) -> str | None:
        with self._lock:
            return self._data["people"].get(rut)


store = Store()
