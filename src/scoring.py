"""Motor de scoring de riesgo (MVP).

Reglas configurables que convierten el raw de una fuente en un puntaje
de 0.0 a 1.0 con etiqueta low / medium / high.
"""

from dataclasses import dataclass

from src.models import CheckData
from src.sources.base import SourceResult


@dataclass
class ScoringConfig:
    peso_causa_penal_rut: float = 0.35
    peso_causa_penal_nombre: float = 0.20
    peso_causa_civil: float = 0.10
    peso_causa_laboral: float = 0.10
    peso_causa_sindical: float = 0.05
    peso_sancion_internacional: float = 0.40
    peso_pep: float = 0.25
    techo_low: float = 0.33
    techo_medium: float = 0.66


def compute_score(data: CheckData, cfg: ScoringConfig | None = None) -> dict:
    cfg = cfg or ScoringConfig()

    score = 0.0
    score += data.causas_penales_rut_match_count * cfg.peso_causa_penal_rut
    score += data.causas_penales_name_match_count * cfg.peso_causa_penal_nombre
    score += data.causas_civiles_count * cfg.peso_causa_civil
    score += data.causas_laborales_count * cfg.peso_causa_laboral
    score += data.causas_sindicales_count * cfg.peso_causa_sindical
    score += data.international_sanctions_count * cfg.peso_sancion_internacional
    score += (1.0 if data.pep else 0.0) * cfg.peso_pep

    score = min(score, 1.0)

    if score <= cfg.techo_low:
        label = "low"
    elif score <= cfg.techo_medium:
        label = "medium"
    else:
        label = "high"

    return {"value": round(score, 2), "label": label}


def merge_resultados(fuentes: list[SourceResult]) -> CheckData:
    """Agrega varias fuentes en un solo CheckData (sumando contadores)."""
    return CheckData(
        causas_penales_count=sum(f.causas_penales_count for f in fuentes),
        causas_penales_rut_match_count=sum(
            f.causas_penales_rut_match_count for f in fuentes
        ),
        causas_penales_name_match_count=sum(
            f.causas_penales_name_match_count for f in fuentes
        ),
        causas_civiles_count=sum(f.causas_civiles_count for f in fuentes),
        causas_laborales_count=sum(f.causas_laborales_count for f in fuentes),
        causas_sindicales_count=sum(f.causas_sindicales_count for f in fuentes),
        international_sanctions_count=sum(
            f.internacional_sanciones_count for f in fuentes
        ),
        pep=any(f.pep for f in fuentes),
    )
