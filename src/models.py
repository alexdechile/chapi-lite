"""Modelos Pydantic para el MVP de Chapi."""

from pydantic import BaseModel
from datetime import datetime


class Score(BaseModel):
    value: float
    label: str  # "low" | "medium" | "high"


class CheckData(BaseModel):
    causas_penales_count: int = 0
    causas_penales_rut_match_count: int = 0
    causas_penales_name_match_count: int = 0
    causas_civiles_count: int = 0
    causas_laborales_count: int = 0
    causas_sindicales_count: int = 0
    international_sanctions_count: int = 0
    pep: bool = False


class Check(BaseModel):
    id: str
    rut: str
    name: str
    data: CheckData
    created_at: datetime
    score: Score
    pdf_report_url: str | None = None
    ai_summary: str = ""
