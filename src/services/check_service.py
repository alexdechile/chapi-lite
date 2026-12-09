"""Servicio de checks: orquesta fuentes de solvencia, scoring, PDF y persistencia."""

from datetime import datetime, timezone
import os
import uuid

from src.models import Check, InternalNote, InternalNoteIn
from src.scoring import compute_score, merge_resultados
from src.services.pdf_service import generate_check_pdf
from src.services.store import Store, store as default_store
from src.sources.base import SourceAdapter
from src.sources.internal_notes import InternalNotesSource
from src.sources.manual_links import default_manual_sources
from src.sources.mock_source import MockSource
from src.utils.rut import validate_rut


def _build_default_sources(store_instance: Store) -> list[SourceAdapter]:
    fuentes: list[SourceAdapter] = [
        InternalNotesSource(store_instance),
        *default_manual_sources(),
    ]
    if os.getenv("CHAPI_USE_MOCK") == "1":
        fuentes.append(MockSource())
    return fuentes


_sources: list[SourceAdapter] | None = None


def set_fuentes(fuentes: list[SourceAdapter] | None) -> None:
    global _sources
    _sources = fuentes


def get_fuentes(store_instance: Store | None = None) -> list[SourceAdapter]:
    if _sources is not None:
        return _sources
    return _build_default_sources(store_instance or default_store)


def run_check(
    rut: str,
    name: str,
    store_instance: Store | None = None,
) -> Check:
    norm_rut = validate_rut(rut)
    st = store_instance or default_store
    fuentes_activas = get_fuentes(st)

    resultados = [s.consultar(norm_rut) for s in fuentes_activas]
    data, fuentes_status = merge_resultados(resultados)
    score = compute_score(data, fuentes=fuentes_status)

    check = Check(
        id=uuid.uuid4().hex[:12],
        rut=norm_rut,
        name=name.strip(),
        data=data,
        fuentes=fuentes_status,
        created_at=datetime.now(timezone.utc),
        score=score,
        pdf_report_url=None,
        ai_summary="",
    )

    check.pdf_report_url = generate_check_pdf(check)
    st.save_check(check.model_dump(mode="json"))
    return check


def get_saved_check(rut: str, store_instance: Store | None = None) -> Check | None:
    norm_rut = validate_rut(rut)
    st = store_instance or default_store
    raw = st.get_check(norm_rut)
    if raw is None:
        return None
    return Check.model_validate(raw)


def add_internal_note(
    payload: InternalNoteIn,
    store_instance: Store | None = None,
) -> InternalNote:
    norm_rut = validate_rut(payload.rut)
    st = store_instance or default_store
    note = InternalNote(
        id=uuid.uuid4().hex[:12],
        rut=norm_rut,
        tipo=payload.tipo,
        detalle=payload.detalle.strip(),
        monto=payload.monto,
        created_at=datetime.now(timezone.utc),
    )
    st.add_note(note.model_dump(mode="json"))
    return note


def list_internal_notes(
    rut: str,
    store_instance: Store | None = None,
) -> list[InternalNote]:
    norm_rut = validate_rut(rut)
    st = store_instance or default_store
    return [InternalNote.model_validate(n) for n in st.get_notes(norm_rut)]
