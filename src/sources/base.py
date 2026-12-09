"""Interfaz base para adaptadores de fuentes de solvencia y crédito."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from datetime import datetime, timezone

from src.models import SourceStatusKind


@dataclass
class SourceResult:
    """Resultado normalizado de una fuente."""

    nombre: str
    status: SourceStatusKind = "ok"
    detail: str = ""
    url_manual: str | None = None
    checked_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    procedimientos_concursales_count: int = 0
    causas_civiles_count: int = 0
    causas_laborales_count: int = 0
    causas_penales_count: int = 0
    multas_laborales_count: int = 0
    alertas_internas_count: int = 0
    sii_inicio_actividades: str | None = None
    sii_rubro: str | None = None
    sii_tramo_ventas: str | None = None


class SourceAdapter(ABC):
    """Interfaz común para cada fuente de datos (Boletín Concursal, notas internas, etc.)."""

    @abstractmethod
    def consultar(self, rut: str) -> SourceResult:
        ...
