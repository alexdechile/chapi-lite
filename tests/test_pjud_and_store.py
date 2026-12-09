from pathlib import Path
from unittest.mock import MagicMock

import pytest

from src.services.store import Store, StoreCorruptedError
from src.sources.pjud import PjudSource


def test_store_raises_on_corrupted_json(tmp_path: Path):
    bad = tmp_path / "store.json"
    bad.write_text("{corrupto", encoding="utf-8")
    with pytest.raises(StoreCorruptedError):
        Store(bad)


def test_store_pagination_and_accents(tmp_path: Path):
    st = Store(tmp_path / "store.json")
    st.add_person("12.345.678-5", "Ferretería José Pérez")
    st.add_person("11.111.111-1", "Comercial María Gómez")

    res = st.name_to_rut("jose perez")
    assert res["total"] == 1
    assert res["results"][0]["rut"] == "12345678-5"

    assert st.name_to_rut("")["total"] == 0

    with pytest.raises(ValueError):
        st.name_to_rut("jose", page=0)
    with pytest.raises(ValueError):
        st.name_to_rut("jose", size=0)


def test_pjud_detects_f5_bobcmn_antibot():
    fake_session = MagicMock()
    resp = MagicMock()
    resp.status_code = 200
    resp.text = '<html><script>window["bobcmn"] = "101110";</script></html>'
    fake_session.get.return_value = resp

    src = PjudSource(session=fake_session)
    src.MIN_INTERVALO_S = 0.0
    result = src.consultar("12345678-5")

    assert result.status == "no_disponible"
    assert "anti-bot" in result.detail.lower()
    fake_session.post.assert_not_called()
