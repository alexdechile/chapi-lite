"""Fuente real de sanciones internacionales y PEP (lista pública, MVP)."""

from src.sources.base import SourceAdapter, SourceResult

SANCIONADOS_RUT = set()  # cargar desde lista (OFAC/SDN) en fase real
PEPS_RUT = set()  # cargar desde lista (PEP) en fase real


class SancionesSource(SourceAdapter):
    nombre = "sanciones"

    def __init__(self, sancionados: set | None = None, peps: set | None = None) -> None:
        self.sancionados = sancionados if sancionados is not None else SANCIONADOS_RUT
        self.peps = peps if peps is not None else PEPS_RUT

    def consultar(self, rut: str) -> SourceResult:
        return SourceResult(
            nombre=self.nombre,
            internacional_sanciones_count=1 if rut in self.sancionados else 0,
            pep=rut in self.peps,
        )
