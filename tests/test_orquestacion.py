"""Checklist del Bloque 20: clasificación, bifurcación, rutas, flujo completo."""
import logging
from unittest.mock import MagicMock

import pytest
from langchain_core.messages import AIMessage
from langchain_core.runnables import RunnableLambda

from enrutamiento import (
    MENSAJE_FALLO_TOTAL,
    construir_cadena_con_enrutamiento,
    construir_cadena_queja_segura,
    construir_flujo_completo,
    construir_paso_clasificacion,
    procesar_mensaje_seguro,
)


def clasificador_fijo(categoria):
    return RunnableLambda(lambda x: categoria)


def rutas_marcadas():
    return dict(
        cadena_queja=RunnableLambda(lambda x: "RUTA_QUEJA"),
        cadena_sugerencia=RunnableLambda(lambda x: "RUTA_SUGERENCIA"),
        cadena_pregunta=RunnableLambda(lambda x: "RUTA_PREGUNTA"),
    )


# ---- Fila 1: clasificación ----
@pytest.mark.parametrize("bruto", [" Queja \n", "QUEJA", "queja"])
def test_clasificacion_normaliza_antes_de_comparar(bruto):
    modelo = MagicMock()
    modelo.return_value = AIMessage(content=bruto)
    assert construir_paso_clasificacion(modelo).invoke({"mensaje": "algo"}) == "queja"


def test_clasificacion_con_texto_vacio_no_rompe():
    modelo = MagicMock()
    modelo.return_value = AIMessage(content="")
    assert construir_paso_clasificacion(modelo).invoke({"mensaje": ""}) == ""


# ---- Fila 2: bifurcación (una prueba por ruta + la ruta por defecto) ----
def test_enrutamiento_va_a_cadena_queja():
    c = construir_cadena_con_enrutamiento(clasificador_fijo("queja"), **rutas_marcadas())
    assert c.invoke({"mensaje": "m"}) == "RUTA_QUEJA"


def test_enrutamiento_va_a_cadena_sugerencia():
    c = construir_cadena_con_enrutamiento(clasificador_fijo("sugerencia"), **rutas_marcadas())
    assert c.invoke({"mensaje": "m"}) == "RUTA_SUGERENCIA"


def test_enrutamiento_va_a_cadena_pregunta():
    c = construir_cadena_con_enrutamiento(clasificador_fijo("pregunta"), **rutas_marcadas())
    assert c.invoke({"mensaje": "m"}) == "RUTA_PREGUNTA"


def test_enrutamiento_usa_default_ante_categoria_desconocida():
    c = construir_cadena_con_enrutamiento(clasificador_fijo("otra_cosa"), **rutas_marcadas())
    assert c.invoke({"mensaje": "m"}) == "RUTA_PREGUNTA"


# ---- Fila 3: rutas con fallback ----
def test_cadena_queja_usa_fallback_ante_fallo_del_modelo():
    def fallar(x):
        raise ConnectionError("simulado")

    segura = construir_cadena_queja_segura(RunnableLambda(fallar))
    assert "equipo" in segura.invoke({"mensaje": "esto no funciona"}).lower()


def test_fallback_secundario_se_prueba_antes_del_texto_fijo():
    def fallar(x):
        raise ConnectionError("simulado")

    segura = construir_cadena_queja_segura(
        RunnableLambda(fallar), alternativas=[RunnableLambda(lambda x: "RESPUESTA_SECUNDARIA")]
    )
    assert segura.invoke({"mensaje": "m"}) == "RESPUESTA_SECUNDARIA"


def test_ruta_sana_no_activa_el_fallback():
    segura = construir_cadena_queja_segura(RunnableLambda(lambda x: "RESPUESTA_NORMAL"))
    assert segura.invoke({"mensaje": "m"}) == "RESPUESTA_NORMAL"


# ---- Fila 4: flujo completo ----
def test_procesar_mensaje_seguro_no_propaga_excepciones():
    clasificacion = MagicMock()
    clasificacion.side_effect = ConnectionError("simulado")
    cadena = construir_cadena_con_enrutamiento(paso_clasificacion=clasificacion)
    assert "no pudimos procesar" in procesar_mensaje_seguro(cadena, "hola").lower()


def test_procesar_mensaje_seguro_registra_el_error(caplog):
    clasificacion = MagicMock()
    clasificacion.side_effect = ConnectionError("simulado")
    cadena = construir_cadena_con_enrutamiento(paso_clasificacion=clasificacion)
    with caplog.at_level(logging.ERROR):
        procesar_mensaje_seguro(cadena, "hola")
    assert "Error procesando mensaje" in caplog.text


def test_procesar_mensaje_seguro_devuelve_resultado_normal_si_todo_va_bien():
    c = construir_cadena_con_enrutamiento(clasificador_fijo("queja"), **rutas_marcadas())
    assert procesar_mensaje_seguro(c, "hola") == "RUTA_QUEJA"


def test_flujo_completo_de_extremo_a_extremo_con_modelo_falso():
    modelo = MagicMock()
    modelo.side_effect = [AIMessage(content=" Queja\n"), AIMessage(content="Lamentamos el problema…")]
    flujo = construir_flujo_completo(modelo)
    assert procesar_mensaje_seguro(flujo, "la app falla") == "Lamentamos el problema…"


def test_flujo_completo_con_modelo_caido_entrega_respuesta():
    modelo = MagicMock()
    modelo.side_effect = ConnectionError("sin red")
    flujo = construir_flujo_completo(modelo)
    assert procesar_mensaje_seguro(flujo, "hola") == MENSAJE_FALLO_TOTAL
