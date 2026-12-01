"""Servicio de checks: orquesta fuentes y scoring (MVP)."""

from src.models import Check, CheckData, Score
from src.scoring import ScoringConfig, compute_score, merge_resultados
from src.sources.base import SourceAdapter
from src.sources.mock_source import MockSource

_sources: list[SourceAdapter] = [MockSource()]


def set_fuentes(fuentes: list[SourceAdapter]) -> None:
    global _sources
    _sources = fuentes


def run_check(rut: str, name: str) -> Check:
    resultados = [s.consultar(rut) for s in _sources]
    data = merge_resultados(resultados)
    score: Score = compute_score(data)  # type: ignore[assignment]

    return Check(
        id="stub",
        rut=rut,
        name=name,
        data=data,
        created_at="2026-12-01T00:00:00Z",
        score=score,  # type: ignore[arg-type]
        pdf_report_url=None,
        ai_summary="",
    )
