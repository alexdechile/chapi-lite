"""Fuente determinista solo para pruebas (desactivada por defecto)."""

import hashlib

from src.sources.base import SourceAdapter, SourceResult


class MockSource(SourceAdapter):
    nombre = "mock"

    def consultar(self, rut: str) -> SourceResult:
        h = int(hashlib.sha256(rut.encode("utf-8")).hexdigest()[:8], 16)
        return SourceResult(
            nombre=self.nombre,
            status="ok",
            detail="Datos simulados deterministas (CHAPI_USE_MOCK=1)",
            procedimientos_concursales_count=1 if (h % 11 == 0) else 0,
            causas_civiles_count=h % 3,
            causas_laborales_count=h % 2,
            causas_penales_count=0,
            multas_laborales_count=h % 2,
            alertas_internas_count=0,
        )
