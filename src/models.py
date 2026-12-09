"""Modelos Pydantic para chapi-lite (evaluación interna de crédito y solvencia)."""

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

SourceStatusKind = Literal["ok", "error", "no_disponible", "manual"]
ScoreLabel = Literal["low", "medium", "high", "unknown"]
NoteKind = Literal["pago_ok", "atraso", "cheque_protestado", "nota"]


class SourceStatus(BaseModel):
    nombre: str
    status: SourceStatusKind
    detail: str = ""
    url_manual: str | None = None
    checked_at: datetime


class Score(BaseModel):
    value: float
    label: ScoreLabel


class CheckData(BaseModel):
    procedimientos_concursales_count: int = 0
    causas_civiles_count: int = 0
    causas_laborales_count: int = 0
    causas_penales_count: int = 0
    multas_laborales_count: int = 0
    alertas_internas_count: int = 0
    sii_inicio_actividades: str | None = None
    sii_rubro: str | None = None
    sii_tramo_ventas: str | None = None


class CheckRequest(BaseModel):
    rut: str = Field(..., min_length=3, max_length=20)
    name: str = Field(..., min_length=1, max_length=200)


class Check(BaseModel):
    id: str
    rut: str
    name: str
    data: CheckData
    fuentes: list[SourceStatus] = Field(default_factory=list)
    created_at: datetime
    score: Score
    pdf_report_url: str | None = None
    ai_summary: str = ""


class InternalNoteIn(BaseModel):
    rut: str = Field(..., min_length=3, max_length=20)
    tipo: NoteKind = "nota"
    detalle: str = Field(..., min_length=1, max_length=500)
    monto: int | None = Field(default=None, ge=0)


class InternalNote(BaseModel):
    id: str
    rut: str
    tipo: NoteKind
    detalle: str
    monto: int | None = None
    created_at: datetime
