"""Adaptadores de fuentes de datos de antecedentes (MVP)."""

from abc import ABC, abstractmethod
from typing import List


class SourceResult:
    """Resultado normalizado de una fuente."""

    def __init__(
        self,
        nombre: str,
        causas_penales_count: int = 0,
        causas_penales_rut_match_count: int = 0,
        causas_penales_name_match_count: int = 0,
        causas_civiles_count: int = 0,
        causas_laborales_count: int = 0,
        causas_sindicales_count: int = 0,
        internacional_sanciones_count: int = 0,
        pep: bool = False,
        fuentes: List[str] | None = None,
    ):
        self.nombre = nombre
        self.causas_penales_count = causas_penales_count
        self.causas_penales_rut_match_count = causas_penales_rut_match_count
        self.causas_penales_name_match_count = causas_penales_name_match_count
        self.causas_civiles_count = causas_civiles_count
        self.causas_laborales_count = causas_laborales_count
        self.causas_sindicales_count = causas_sindicales_count
        self.internacional_sanciones_count = internacional_sanciones_count
        self.pep = pep
        self.fuentes = fuentes or []


class SourceAdapter(ABC):
    """Interfaz común para cada fuente de datos (SII, Poder Judicial, …)."""

    @abstractmethod
    def consultar(self, rut: str) -> SourceResult:
        ...
