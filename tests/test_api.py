from pathlib import Path

from fastapi.testclient import TestClient

from src.main import app
from src.services import check_service, pdf_service
from src.services.store import Store
from src.routers import identity


def test_api_check_notes_and_readonly_get(tmp_path: Path, monkeypatch):
    test_store = Store(tmp_path / "store.json")
    monkeypatch.setattr(check_service, "default_store", test_store)
    monkeypatch.setattr(identity, "store", test_store)
    monkeypatch.setattr(pdf_service, "REPORTS_DIR", tmp_path / "reports")
    check_service.set_fuentes(None)

    client = TestClient(app)

    assert client.get("/health").json() == {"status": "ok"}

    # RUT inválido -> 422
    bad = client.post("/api/check", json={"rut": "12345678-0", "name": "Malo"})
    assert bad.status_code == 422

    # GET inexistente -> 404 (no crea ni muta)
    missing = client.get("/api/check/12345678-5")
    assert missing.status_code == 404

    # Registrar nota interna negativa (cheque protestado)
    note_resp = client.post(
        "/api/check/notes",
        json={
            "rut": "12.345.678-5",
            "tipo": "cheque_protestado",
            "detalle": "Cheque devuelto falta fondos",
            "monto": 450000,
        },
    )
    assert note_resp.status_code == 200
    assert note_resp.json()["rut"] == "12345678-5"

    # Crear check -> alerta interna impacta score y genera PDF seguro
    created = client.post("/api/check", json={"rut": "12.345.678-5", "name": "Constructora Norte SpA"})
    assert created.status_code == 200
    body = created.json()
    assert body["rut"] == "12345678-5"
    assert body["data"]["alertas_internas_count"] == 1
    assert body["score"]["label"] == "medium"
    assert body["score"]["value"] == 0.35
    assert Path(body["pdf_report_url"]).exists()
    assert any(f["nombre"] == "historial_interno" and f["status"] == "ok" for f in body["fuentes"])

    # GET posterior devuelve el mismo check sin sobrescribir nombre ni ID
    fetched = client.get("/api/check/12.345.678-5")
    assert fetched.status_code == 200
    assert fetched.json()["id"] == body["id"]
    assert fetched.json()["name"] == "Constructora Norte SpA"

    # Identidad: rut-to-name y name-to-rut
    r2n = client.post("/api/rut-to-name", json={"rut": "12345678-5"})
    assert r2n.status_code == 200
    assert r2n.json()["name"] == "Constructora Norte SpA"

    n2r = client.post("/api/name-to-rut", json={"name": "constructora norte"})
    assert n2r.status_code == 200
    assert n2r.json()["total"] == 1
