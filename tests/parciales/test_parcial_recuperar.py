"""Pruebas parciales de buscar_orientaciones (el recuperador del corpus)."""
from servicio.logica import CORPUS, buscar_orientaciones


def _fuentes(relato):
    return [e["fuente"] for e in buscar_orientaciones(relato)]


def test_despido_trae_la_orientacion_de_despido():
    assert _fuentes("Me despidieron sin finiquito") == [
        "orientacion_despido_finiquito.md"
    ]


def test_tema_fuera_del_corpus_devuelve_lista_vacia():
    assert buscar_orientaciones("Mi vecino levanto un muro medianero") == []


def test_no_distingue_mayusculas_ni_tildes():
    assert _fuentes("Pensión de ALIMENTOS") == [
        "orientacion_pension_alimentos.md"
    ]


def test_varios_temas_traen_varias_orientaciones_en_orden_del_corpus():
    assert _fuentes("Me despidieron y tengo una deuda") == [
        "orientacion_despido_finiquito.md",
        "orientacion_deudas_cobranza.md",
    ]


def test_contrato_cada_entrada_tiene_fuente_y_texto():
    for entrada in CORPUS:
        assert isinstance(entrada["fuente"], str)
        assert isinstance(entrada["texto"], str)
    for relato in ("", "hola", "despido y acoso", "deuda y sii"):
        encontradas = buscar_orientaciones(relato)
        assert isinstance(encontradas, list)
        for entrada in encontradas:
            assert isinstance(entrada["fuente"], str)
            assert isinstance(entrada["texto"], str)


def test_acosa_trae_la_orientacion_de_acoso():
    assert _fuentes("Mi jefe me acosa") == ["orientacion_acoso_laboral.md"]


def test_pension_alimenticia_trae_la_orientacion_de_pension():
    assert _fuentes("No paga la pensión alimenticia") == [
        "orientacion_pension_alimentos.md"
    ]
