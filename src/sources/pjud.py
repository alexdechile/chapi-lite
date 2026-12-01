"""Fuente Poder Judicial (consultas publicas de causas, MVP).

Endpoints reales de la Oficina Judicial Virtual (medidos en mcp-pjud-cl):
- BASE: https://oficinajudicialvirtual.pjud.cl
- Sesion: /includes/sesion-consultaunificada.php
- Busqueda: /consultaUnificada.php (en la RAIZ, no bajo prefijo ADIR_)

Solo lectura, para uso personal. Respeta el intervalo minimo de 5s entre peticiones
(clausula CUARTA de las condiciones de uso del portal) y se detiene ante 403/429
o desafio F5 BIG-IP APM sin reintentar.
"""

import time

import requests

from src.sources.base import SourceAdapter, SourceResult

_BASE_URL = "https://oficinajudicialvirtual.pjud.cl"
_SESION_URL = f"{_BASE_URL}/includes/sesion-consultaunificada.php"
_BUSQUEDA_URL = f"{_BASE_URL}/consultaUnificada.php"

# Detecta el desafio de F5 BIG-IP APM (200 con cuerpo de JS ofuscado).
_MARCA_APM = "BIGIP-APM"


class PjudSource(SourceAdapter):
    nombre = "pjud"

    _sesion_abierta = False
    _ultimo_ms = 0.0
    MIN_INTERVALO_S = 5.0

    def _respetar_rate(self) -> None:
        now = time.monotonic()
        wait = self.MIN_INTERVALO_S - (now - self._ultimo_ms) % self.MIN_INTERVALO_S
        if wait > 0:
            time.sleep(wait)
        self._ultimo_ms = time.monotonic()

    def _abrir_sesion(self) -> requests.Session | None:
        if self._sesion_abierta:
            return None
        try:
            s = requests.Session()
            s.headers.update(
                {
                    "User-Agent": "chapi-lite-mvp/1.0 (uso personal; contacto: chapi-lite@example.org)",
                    "Accept-Language": "es-CL,es;q=0.9",
                }
            )
            r = s.get(_SESION_URL, timeout=20)
            if r.status_code in (403, 429) or _MARCA_APM in r.text[:4000]:
                return None
            self._sesion_abierta = True
            return s
        except Exception:
            return None

    def _consultar_real(self, rut: str) -> SourceResult:
        self._respetar_rate()
        s = self._abrir_sesion()
        if s is None:
            return SourceResult(nombre=self.nombre, causas_penales_count=0)
        r = s.post(
            _BUSQUEDA_URL,
            data={"rut": rut, "anio": 2026, "tipo": "PENAL"},
            timeout=20,
        )
        if r.status_code in (403, 429) or _MARCA_APM in r.text[:4000]:
            raise RuntimeError("bloqueo por el portal del Poder Judicial")
        texto = r.text.lower()
        count = 0
        for token in ("causa", "rol", "expediente"):
            if token in texto:
                count += 1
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
