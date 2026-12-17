"""Pruebas de la lectura de configuracion y del endpoint /salud ampliado."""
import pytest
from fastapi.testclient import TestClient

from servicio import config
from servicio.main import app

cliente = TestClient(app)


def test_importar_sin_clave_no_falla(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    assert config.modelo_configurado() is False


def test_clave_modelo_falla_con_mensaje_claro_si_falta(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    with pytest.raises(config.ConfiguracionIncompleta, match="GEMINI_API_KEY"):
        config.clave_modelo()


def test_entorno_por_omision_y_con_valor(monkeypatch):
    monkeypatch.delenv("ENTORNO", raising=False)
    assert config.entorno() == "desarrollo"
    monkeypatch.setenv("ENTORNO", "produccion")
    assert config.entorno() == "produccion"


def test_salud_sin_clave(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    r = cliente.get("/salud")
    assert r.status_code == 200
    assert r.json()["estado"] == "ok"
    assert r.json()["modelo"] == "sin clave"


def test_salud_con_clave_no_la_revela(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "clave-falsa-123")
    r = cliente.get("/salud")
    assert r.json()["modelo"] == "configurado"
    assert "clave-falsa-123" not in r.text
