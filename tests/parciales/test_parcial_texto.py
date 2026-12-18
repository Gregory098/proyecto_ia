"""Pruebas parciales de normalizar y contiene (comparacion de palabras)."""
from servicio.logica import contiene, normalizar


def test_normalizar_quita_tildes_y_mayusculas():
    assert normalizar("DESPIDO, ¿Qué Más?") == "despido, ¿que mas?"


def test_contiene_encuentra_el_inicio_de_una_palabra():
    assert contiene("me despidieron ayer", ("despid",)) is True


def test_contiene_no_encuentra_en_medio_de_una_palabra():
    # 'iva' no debe coincidir con 'activa' (ver el docstring de contiene).
    assert contiene("mi cuenta esta activa", ("iva",)) is False


def test_contiene_texto_vacio_o_sin_palabras():
    assert contiene("", ("iva",)) is False
    assert contiene("hola", ()) is False


def test_contrato_normalizar_da_texto_y_contiene_da_booleano():
    for texto in ("", "hola", "SII e IVA", "Pensión"):
        assert isinstance(normalizar(texto), str)
        assert isinstance(contiene(normalizar(texto), ("sii",)), bool)
