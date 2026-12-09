"""Fuente interna: historial propio de alertas de pago y crédito por RUT."""

from src.services.store import Store, store as default_store
from src.sources.base import SourceAdapter, SourceResult

_ALERTA_TIPOS = {"atraso", "cheque_protestado"}


class InternalNotesSource(SourceAdapter):
    nombre = "historial_interno"

    def __init__(self, store_instance: Store | None = None) -> None:
        self._store = store_instance or default_store

    def consultar(self, rut: str) -> SourceResult:
        notas = self._store.get_notes(rut)
        alertas = [n for n in notas if n.get("tipo") in _ALERTA_TIPOS]
        detail = (
            f"{len(alertas)} alerta(s) en {len(notas)} registro(s) interno(s)"
            if notas
            else "Sin historial interno previo"
        )
        return SourceResult(
            nombre=self.nombre,
            status="ok",
            detail=detail,
            alertas_internas_count=len(alertas),
        )
