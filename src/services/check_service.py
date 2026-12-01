"""Servicio de checks: orquesta fuentes, scoring, PDF y persistencia (MVP)."""

from src.models import Check, CheckData, Score
from src.scoring import ScoringConfig, compute_score, merge_resultados
from src.services.pdf_service import generate_check_pdf
from src.services.store import store
from src.sources.base import SourceAdapter
from src.sources.mock_source import MockSource
from src.sources.pjud import PjudSource
from src.sources.sanciones import SancionesSource

_sources: list[SourceAdapter] = [MockSource(), PjudSource(), SancionesSource()]


def set_fuentes(fuentes: list[SourceAdapter]) -> None:
    global _sources
    _sources = fuentes


def run_check(rut: str, name: str) -> Check:
    resultados = [s.consultar(rut) for s in _sources]
    data = merge_resultados(resultados)
    score: Score = compute_score(data)  # type: ignore[assignment]

    check = Check(
        id="stub",
        rut=rut,
        name=name,
        data=data,
        created_at="2026-12-01T00:00:00Z",
        score=score,  # type: ignore[arg-type]
        pdf_report_url=None,
        ai_summary="",
    )

    pdf_path = generate_check_pdf(check)
    check.pdf_report_url = pdf_path

    store.save_check(check.model_dump(mode="json"))

    return check
