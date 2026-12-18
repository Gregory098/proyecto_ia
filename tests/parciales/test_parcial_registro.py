"""Pruebas parciales del registro de casos (archivo JSON por lineas).

Cada prueba usa una carpeta temporal: nunca toca el registro real.
"""
import json
import re

import pytest

from servicio import logica
from servicio.esquemas import CasoRegistrado


@pytest.fixture
def registro(tmp_path, monkeypatch):
    ruta = tmp_path / "registro.jsonl"
    monkeypatch.setenv("REGISTRO_CASOS", str(ruta))
    return ruta


def test_el_primer_caso_es_caso_0001(registro):
    assert logica.registrar_caso("laboral", "media", 50)["caso_id"] == "CASO-0001"


def test_los_casos_se_numeran_en_secuencia(registro):
    ids = [logica.registrar_caso("civil", "baja", 20)["caso_id"] for _ in range(3)]
    assert ids == ["CASO-0001", "CASO-0002", "CASO-0003"]


def test_el_caso_queda_pendiente_de_revision_del_abogado(registro):
    fila = logica.registrar_caso("laboral", "media", 50)
    assert fila["estado"] == "pendiente_revision_abogado"


def test_obtener_caso_devuelve_la_fila_o_none(registro):
    fila = logica.registrar_caso("laboral", "media", 50)
    assert logica.obtener_caso("CASO-0001") == fila
    assert logica.obtener_caso("CASO-9999") is None


def test_el_archivo_no_guarda_el_texto_del_relato(registro):
    logica.registrar_caso("laboral", "media", 50)
    fila = json.loads(registro.read_text(encoding="utf-8").splitlines()[0])
    assert set(fila) == {
        "caso_id", "estado", "materia", "urgencia", "n_caracteres", "fecha",
    }


def test_contrato_la_fila_sirve_para_la_respuesta_de_la_api(registro):
    fila = logica.registrar_caso("civil", "baja", 12)
    assert re.fullmatch(r"CASO-\d{4}", fila["caso_id"])
    assert isinstance(fila["n_caracteres"], int)
    assert isinstance(fila["fecha"], str)
    CasoRegistrado(**fila)  # si la forma no calza, esto falla
