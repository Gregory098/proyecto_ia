"""Pruebas del servicio desde dentro (sin servidor): la tabla de casos más
los errores 503 y 500."""
import pytest
from fastapi.testclient import TestClient

from casos import CASOS, ejecutar_caso
from servicio import logica
from servicio.main import app

cliente = TestClient(app, raise_server_exceptions=False)
RELATO = {"relato": "Me despidieron sin carta de aviso", "tipo_cliente": "persona"}


@pytest.fixture(scope="module", autouse=True)
def registro_temporal(tmp_path_factory):
    """El registro de las pruebas va a un archivo temporal, no al real."""
    mp = pytest.MonkeyPatch()
    ruta = tmp_path_factory.mktemp("registro") / "casos.jsonl"
    mp.setenv("REGISTRO_CASOS", str(ruta))
    yield
    mp.undo()


@pytest.mark.parametrize("caso", CASOS, ids=[c["id"] for c in CASOS])
def test_caso(caso):
    ok, estado, cuerpo = ejecutar_caso(cliente, caso)
    assert ok, (
        f"{caso['id']}: esperado {caso['estado']} con "
        f"{caso['contiene']!r}, obtenido {estado}: {cuerpo[:80]}"
    )


def test_modelo_caido_responde_503_y_no_registra(monkeypatch):
    """CA-11: si el modelo falla, 503 con formato común y sin caso nuevo."""
    def falla(relato):
        raise logica.ModeloNoDisponible()

    monkeypatch.setattr(logica, "triage", falla)
    antes = len(logica._leer_registro())
    r = cliente.post("/casos", json=RELATO)
    assert r.status_code == 503
    assert r.json()["codigo"] == "servicio_no_disponible"
    assert len(logica._leer_registro()) == antes


def test_error_interno_no_filtra_detalles(monkeypatch):
    """Un fallo imprevisto da 500 genérico: el mensaje de la excepción no sale."""
    def falla(relato, tipo_cliente):
        raise RuntimeError("dato sensible del cliente")

    monkeypatch.setattr(logica, "procesar_caso", falla)
    r = cliente.post("/casos", json=RELATO)
    assert r.status_code == 500
    assert r.json() == {
        "codigo": "error_interno",
        "mensaje": "Ocurrio un error inesperado.",
    }
    assert "sensible" not in r.text


def test_relato_vacio_no_llama_al_modelo(monkeypatch):
    """CA-02: un relato vacío se rechaza antes de llegar a la lógica."""
    def no_debe_llamarse(*args, **kwargs):
        raise AssertionError("se llamo a la logica con un relato vacio")

    monkeypatch.setattr(logica, "procesar_caso", no_debe_llamarse)
    r = cliente.post("/casos", json={"relato": "", "tipo_cliente": "persona"})
    assert r.status_code == 422


def test_el_422_no_repite_el_relato():
    """El error no devuelve el valor recibido (podría ser un dato personal)."""
    secreto = "Mi RUT es 12.345.678-9 y no me pagan"
    r = cliente.post("/casos", json={"relato": secreto, "tipo_cliente": "gobierno"})
    assert r.status_code == 422
    assert "12.345.678" not in r.text
