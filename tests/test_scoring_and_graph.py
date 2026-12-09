from src.graph import Graph
from src.models import CheckData
from src.scoring import compute_score, merge_resultados
from src.sources.base import SourceResult


def test_compute_score_unknown_when_no_ok_sources():
    resultados = [
        SourceResult(nombre="pjud_ojv", status="no_disponible", detail="F5"),
        SourceResult(nombre="sii", status="manual", detail="CAPTCHA"),
    ]
    data, fuentes = merge_resultados(resultados)
    score = compute_score(data, fuentes=fuentes)
    assert score.label == "unknown"
    assert score.value == 0.0


def test_compute_score_high_on_concursal():
    resultados = [
        SourceResult(
            nombre="boletin_concursal",
            status="ok",
            procedimientos_concursales_count=1,
        )
    ]
    data, fuentes = merge_resultados(resultados)
    score = compute_score(data, fuentes=fuentes)
    assert score.label == "high"
    assert score.value == 0.7


def test_compute_score_medium_on_internal_alert():
    data = CheckData(alertas_internas_count=1)
    score = compute_score(data)
    assert score.label == "medium"
    assert score.value == 0.35


def test_graph_detects_direct_and_indirect_conflicts_only_for_decision_rut():
    g = Graph()
    g.add_edge("11111111-1", "76000000-1", "socio")
    g.add_edge("22222222-2", "11111111-1", "cónyuge")
    g.add_edge("33333333-3", "76000000-1", "director")

    # Conflicto indirecto: decision_rut (22222222-2) es cónyuge de socio (11111111-1)
    conflicts = g.detect_conflicts("76000000-1", "22222222-2")
    assert len(conflicts) == 1
    assert conflicts[0].persona_rut == "11111111-1"
    assert "indirecto" in conflicts[0].tipo

    # Conflicto directo: decision_rut es socio directo
    direct = g.detect_conflicts("76000000-1", "11111111-1")
    assert len(direct) == 1
    assert direct[0].tipo == "directo_socio"

    # Sin conflicto: tercero no vinculado a nadie de la empresa
    none = g.detect_conflicts("76000000-1", "99999999-9")
    assert none == []
