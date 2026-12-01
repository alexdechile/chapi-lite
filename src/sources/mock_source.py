"""Fuente mock determinista para el MVP.

Devuelve datos realistas y **deterministas** por RUT (misma consulta, mismo
resultado), como hace Chapi al reutilizar el check del mes en curso.
No son datos reales: es un placeholder hasta integrar fuentes oficiales.
"""

from hashlib import md5

from src.sources.base import SourceAdapter, SourceResult


def _rut_hash(rut: str) -> int:
    return int(md5(rut.encode()).hexdigest(), 16)


class MockSource(SourceAdapter):
    nombre = "mock"

    def consultar(self, rut: str) -> SourceResult:
        h = _rut_hash(rut)
        causas_penales = h % 3  # 0, 1 o 2 causas penales
        rut_match = h % 5 == 0  # 20% de los RUT hacen match por RUT
        name_match = h % 7 == 0  # 14% hacen match por nombre
        civiles = h % 4
        laborales = h % 3
        sindicales = h % 2
        sanciones = h % 11 == 0  # 9% sanciones internacionales
        pep = h % 13 == 0  # 7% PEP

        return SourceResult(
            nombre=self.nombre,
            causas_penales_count=causas_penales,
            causas_penales_rut_match_count=1 if rut_match else 0,
            causas_penales_name_match_count=1 if name_match else 0,
            causas_civiles_count=civiles,
            causas_laborales_count=laborales,
            causas_sindicales_count=sindicales,
            internacional_sanciones_count=1 if sanciones else 0,
            pep=pep,
            fuentes=[self.nombre],
        )
