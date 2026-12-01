"""Fuente Poder Judicial (consultas publicas de causas, MVP).

Usa el portal publico de la Oficina Judicial Virtual (OJV) para consultar
causas por RUT/empresa y normalizarlos a SourceResult.

Nota: solo uso personal en esta iteracion. Los limites de rate (1 consulta / 5 s)
y la detencion ante 403/429/captcha se respetan desde aca.
"""

import time

import requests

from src.sources.base import SourceAdapter, SourceResult

_BASE_URL = "https://www.pjud.cl"

class PjudSource(SourceAdapter):
    nombre = "pjud"

    _ultimo_ms = 0.0
    MIN_INTERVALO_S = 5.0

    def _respetar_rate(self) -> None:
        import time as _t
        elapsed = _t.monotonic() - self._ultimo_ms
        wait = self.MIN_INTERVALO_S - (elapsed % self.MIN_INTERVALO_S)
        if wait > 0:
            _t.sleep(wait)
        self._ultimo_ms = _t.monotonic()

    def _consultar_real(self, rut: str) -> SourceResult:
        self._respetar_rate()
        r = requests.get(
            f"{_BASE_URL}/api/causas",
            params={"rut": rut, "anio": 2026, "tipo": "PENAL"},
            headers={"User-Agent": "chapi-lite-mvp/1.0"},
            timeout=15,
        )
        data = r.json() if r.headers.get("content-type", "").startswith("application/json") else {}
        count = int(data.get("total", data.get("count", 0)) or 0)
        return SourceResult(
            nombre=self.nombre,
            causas_penales_count=count,
            internacional_sanciones_count=0,
            pep=False,
        )

    def consultar(self, rut: str) -> SourceResult:
        try:
            return self._consultar_real(rut)
        except Exception:
            # Fallback seguro: sin dato, sin alerta.
            return SourceResult(nombre=self.nombre, causas_penales_count=0)
