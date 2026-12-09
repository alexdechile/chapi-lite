"""Enlaces de verificación manual para portales con anti-bot o CAPTCHA."""

from src.sources.base import SourceAdapter, SourceResult


class ManualLinkSource(SourceAdapter):
    """Fuente informativa que registra un enlace directo para revisión manual en navegador."""

    def __init__(self, nombre: str, url_manual: str, detail: str) -> None:
        self.nombre = nombre
        self.url_manual = url_manual
        self.detail = detail

    def consultar(self, rut: str) -> SourceResult:
        return SourceResult(
            nombre=self.nombre,
            status="manual",
            detail=self.detail,
            url_manual=self.url_manual,
        )


def default_manual_sources() -> list[SourceAdapter]:
    return [
        ManualLinkSource(
            nombre="pjud_ojv",
            url_manual="https://oficinajudicialvirtual.pjud.cl/",
            detail="Consulta manual en navegador (portal protegido con anti-bot F5).",
        ),
        ManualLinkSource(
            nombre="boletin_concursal",
            url_manual="https://www.boletinconcursal.cl/boletin/procedimientos",
            detail="Consulta manual por RUT (buscador protegido con reCAPTCHA).",
        ),
        ManualLinkSource(
            nombre="sii_situacion_tributaria",
            url_manual="https://zeus.sii.cl/cvc/stc/stc.html",
            detail="Consulta manual de inicio de actividades y giros (portal con CAPTCHA).",
        ),
    ]
