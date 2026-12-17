"""Pruebas de la interfaz (formulario) sin necesidad de levantar la API."""
from fastapi.testclient import TestClient

from interfaz import main as interfaz

cliente = TestClient(interfaz.app)


def test_pagina_tiene_el_formulario():
    r = cliente.get("/")
    assert r.status_code == 200
    assert 'id="relato"' in r.text and "tipo_cliente" in r.text


def test_salud_de_la_interfaz():
    assert cliente.get("/salud").json()["estado"] == "ok"


def test_responde_502_si_la_api_no_esta(monkeypatch):
    monkeypatch.setattr(interfaz, "API_URL", "http://127.0.0.1:9")
    r = cliente.post("/enviar", json={"relato": "Me despidieron sin pagar el finiquito"})
    assert r.status_code == 502
    assert r.json()["codigo"] == "api_no_disponible"


def test_rechaza_cuerpos_enormes():
    r = cliente.post("/enviar", content=b"a" * (interfaz.LIMITE_CUERPO + 1))
    assert r.status_code == 413
