import pytest
from metricas import (
    contar_coincidencias,
    calcular_precision_cobertura_f1,
    calcular_metricas,
    resumir_metricas,
)
from pipeline_texto import procesar_texto


def test_ejemplo_calculado_a_mano_gato_sofa():
    ref = procesar_texto("El gato duerme en el sofá.")
    resp = procesar_texto("El gato duerme en el sillón todo el día.")
    m = calcular_precision_cobertura_f1(ref, resp)
    assert contar_coincidencias(ref, resp) == 5
    assert m["precision"] == pytest.approx(5 / 9)
    assert m["cobertura"] == pytest.approx(5 / 6)
    assert m["f1"] == pytest.approx(0.667, abs=0.001)


def test_repeticiones_cuentan_a_diferencia_de_set():
    ref = ["el", "gato"]
    resp = ["el", "gato", "el", "gato"]
    m = calcular_precision_cobertura_f1(ref, resp)
    assert m["cobertura"] == 1.0
    assert m["precision"] == 0.5  # con set() habría dado 100 %


def test_listas_vacias_no_dividen_por_cero():
    vacio = {"precision": 0.0, "cobertura": 0.0, "f1": 0.0}
    assert calcular_precision_cobertura_f1([], ["a"]) == vacio
    assert calcular_precision_cobertura_f1(["a"], []) == vacio


def test_sin_coincidencias_da_cero():
    assert calcular_precision_cobertura_f1(["a"], ["b"])["f1"] == 0.0


def test_limite_sinonimo_perfecto_puntua_medio():
    m = calcular_metricas("El auto es veloz.", "El vehículo es rápido.")
    assert m["f1"] == pytest.approx(0.5)


def test_limite_dato_equivocado_puntua_alto():
    m = calcular_metricas("Python fue creado en 1991.", "Python fue creado en 1989.")
    assert m["f1"] == pytest.approx(0.8)


def test_limite_negacion_ausente_puntua_casi_perfecto():
    m = calcular_metricas("Python no es un lenguaje compilado.", "Python es un lenguaje compilado.")
    assert m["precision"] == 1.0
    assert m["f1"] == pytest.approx(0.909, abs=0.001)


def test_limite_omitir_el_dato_mas_importante():
    m = calcular_metricas(
        "El equipo ganó el partido por 3 goles a 1, en su estadio local.",
        "El equipo ganó el partido en su estadio local.",
    )
    assert m["precision"] == 1.0
    assert m["cobertura"] == pytest.approx(0.643, abs=0.001)
    assert m["f1"] == pytest.approx(0.783, abs=0.001)


def test_calcular_metricas_ignora_formato():
    assert calcular_metricas("El cielo es azul.", "el cielo es azul")["f1"] == 1.0


def test_resumir_metricas_promedia_y_maneja_lista_vacia():
    r = [{"precision": 1, "cobertura": 0, "f1": 0.5}, {"precision": 0, "cobertura": 1, "f1": 0.5}]
    assert resumir_metricas(r) == {"precision_promedio": 0.5, "cobertura_promedio": 0.5, "f1_promedio": 0.5}
    assert resumir_metricas([])["f1_promedio"] == 0
