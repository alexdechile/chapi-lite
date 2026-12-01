"""Servicio de checks: stub para el MVP."""


def run_check(rut: str, name: str) -> dict:
    # TODO: integrar fuentes reales (SII, Poder Judicial, etc.)
    return {
        "id": "stub",
        "rut": rut,
        "name": name,
        "data": {
            "causas_penales_count": 0,
            "causas_penales_rut_match_count": 0,
            "causas_penales_name_match_count": 0,
            "causas_civiles_count": 0,
            "causas_laborales_count": 0,
            "causas_sindicales_count": 0,
            "international_sanctions_count": 0,
            "pep": False,
        },
        "created_at": "2026-12-01T00:00:00Z",
        "score": {"value": 0.0, "label": "low"},
        "pdf_report_url": None,
        "ai_summary": "",
    }
