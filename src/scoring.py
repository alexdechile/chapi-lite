"""Motor de scoring de riesgo de crédito y solvencia (uso interno).

Convierte señales de solvencia (procedimientos concursales, causas civiles/laborales,
alertas internas de pago, multas) en un puntaje 0.0–1.0 con etiqueta
low / medium / high / unknown.
"""

from dataclasses import dataclass

from src.models import CheckData, Score, SourceStatus
from src.sources.base import SourceResult


@dataclass
class ScoringConfig:
    peso_concursal: float = 0.70
    peso_alerta_interna: float = 0.35
    peso_causa_civil: float = 0.20
    peso_causa_laboral: float = 0.20
    peso_multa_laboral: float = 0.15
    peso_causa_penal: float = 0.25
    techo_low: float = 0.33
    techo_medium: float = 0.66


def compute_score(
    data: CheckData,
    fuentes: list[SourceStatus] | None = None,
    cfg: ScoringConfig | None = None,
) -> Score:
    cfg = cfg or ScoringConfig()

    if fuentes is not None and not any(f.status == "ok" for f in fuentes):
        return Score(value=0.0, label="unknown")

    score = 0.0
    score += data.procedimientos_concursales_count * cfg.peso_concursal
    score += data.alertas_internas_count * cfg.peso_alerta_interna
    score += data.causas_civiles_count * cfg.peso_causa_civil
    score += data.causas_laborales_count * cfg.peso_causa_laboral
    score += data.multas_laborales_count * cfg.peso_multa_laboral
    score += data.causas_penales_count * cfg.peso_causa_penal

    score = min(score, 1.0)

    if score <= cfg.techo_low:
        label = "low"
    elif score <= cfg.techo_medium:
        label = "medium"
    else:
        label = "high"

    return Score(value=round(score, 2), label=label)


def merge_resultados(resultados: list[SourceResult]) -> tuple[CheckData, list[SourceStatus]]:
    """Agrega resultados de fuentes en CheckData + trazabilidad por fuente."""
    ok_results = [r for r in resultados if r.status == "ok"]

    sii_inicio = next((r.sii_inicio_actividades for r in ok_results if r.sii_inicio_actividades), None)
    sii_rubro = next((r.sii_rubro for r in ok_results if r.sii_rubro), None)
    sii_tramo = next((r.sii_tramo_ventas for r in ok_results if r.sii_tramo_ventas), None)

    data = CheckData(
        procedimientos_concursales_count=sum(r.procedimientos_concursales_count for r in ok_results),
        causas_civiles_count=sum(r.causas_civiles_count for r in ok_results),
        causas_laborales_count=sum(r.causas_laborales_count for r in ok_results),
        causas_penales_count=sum(r.causas_penales_count for r in ok_results),
        multas_laborales_count=sum(r.multas_laborales_count for r in ok_results),
        alertas_internas_count=sum(r.alertas_internas_count for r in ok_results),
        sii_inicio_actividades=sii_inicio,
        sii_rubro=sii_rubro,
        sii_tramo_ventas=sii_tramo,
    )

    fuentes = [
        SourceStatus(
            nombre=r.nombre,
            status=r.status,
            detail=r.detail,
            url_manual=r.url_manual,
            checked_at=r.checked_at,
        )
        for r in resultados
    ]
    return data, fuentes
