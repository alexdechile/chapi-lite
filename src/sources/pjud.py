"""Fuente Poder Judicial (desactivada por defecto: OJV usa desafío anti-bot F5).

Se mantiene el adaptador limpio y con detección correcta de bloqueo (bobcmn / BIGIP-APM /
cookies TS...) para que, si alguna vez el portal habilita acceso público sin desafío JS,
no falle silenciosamente ni bloquee el proceso.
"""

from datetime import datetime, timezone
from threading import Lock
import time

import requests

from src.sources.base import SourceAdapter, SourceResult

_BASE_URL = "https://oficinajudicialvirtual.pjud.cl"
_SESION_URL = f"{_BASE_URL}/includes/sesion-consultaunificada.php"
_BUSQUEDA_URL = f"{_BASE_URL}/consultaUnificada.php"

_ANTIBOT_MARKERS = ("BIGIP-APM", 'window["bobcmn"]', "bobcmn")


class PjudSource(SourceAdapter):
    nombre = "pjud_ojv"
    MIN_INTERVALO_S = 5.0

    def __init__(self, session: requests.Session | None = None) -> None:
        self._lock = Lock()
        self._ultimo_s = 0.0
        self._session = session
        self._sesion_iniciada = False

    def _respetar_rate(self) -> None:
        with self._lock:
            now = time.monotonic()
            if self._ultimo_s > 0.0:
                elapsed = now - self._ultimo_s
                wait = self.MIN_INTERVALO_S - elapsed
                if wait > 0:
                    time.sleep(wait)
            self._ultimo_s = time.monotonic()

    @staticmethod
    def _es_bloqueo(resp: requests.Response) -> bool:
        if resp.status_code in (403, 429):
            return True
        sample = resp.text[:4000]
        return any(m in sample for m in _ANTIBOT_MARKERS)

    def _obtener_sesion(self) -> requests.Session | None:
        if self._session is None:
            self._session = requests.Session()
            self._session.headers.update(
                {
                    "User-Agent": "chapi-lite/1.0 (uso interno)",
                    "Accept-Language": "es-CL,es;q=0.9",
                }
            )
        if not self._sesion_iniciada:
            r = self._session.get(_SESION_URL, timeout=15)
            if self._es_bloqueo(r):
                return None
            self._sesion_iniciada = True
        return self._session

    def consultar(self, rut: str) -> SourceResult:
        try:
            self._respetar_rate()
            s = self._obtener_sesion()
            if s is None:
                return SourceResult(
                    nombre=self.nombre,
                    status="no_disponible",
                    detail="Bloqueado por desafío anti-bot F5 en OJV; verificar manualmente.",
                    url_manual=f"{_BASE_URL}/",
                )
            anio = datetime.now(timezone.utc).year
            r = s.post(
                _BUSQUEDA_URL,
                data={"rut": rut, "anio": anio, "tipo": "CIVIL"},
                timeout=15,
            )
            if self._es_bloqueo(r):
                self._sesion_iniciada = False
                return SourceResult(
                    nombre=self.nombre,
                    status="no_disponible",
                    detail="Bloqueado por portal OJV; verificar manualmente.",
                    url_manual=f"{_BASE_URL}/",
                )
            return SourceResult(
                nombre=self.nombre,
                status="no_disponible",
                detail="Respuesta recibida sin parser estructurado habilitado.",
                url_manual=f"{_BASE_URL}/",
            )
        except Exception as exc:
            return SourceResult(
                nombre=self.nombre,
                status="error",
                detail=f"Error al consultar PJUD: {type(exc).__name__}",
                url_manual=f"{_BASE_URL}/",
            )
