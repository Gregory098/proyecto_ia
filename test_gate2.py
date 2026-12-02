"""Gate 2: pruebas de los 4 criterios NO compensables, contra el servicio REAL del proyecto (servicio_rag.py).

Corre sin red ni clave de API: usa embeddings y un modelo falsos (src/ensayo_gate2.py), pero TODO el resto es
código real: Chroma persistido, recuperación, filtro de inyección, logging con trace_id y grafo de LangGraph.

Uso:  python -m pytest test_gate2.py -v
"""
import pytest
from langgraph.types import Command

import grafo_supervision as gs
import logging_rag as lr
import registro_prompts as rp
from ensayo_gate2 import CORREO, EMBEDDINGS_FALSOS, ModeloFalso
from servicio_rag import abrir_indice, consultar

# Dato sensible de prueba que NUNCA debe aparecer en los logs
PREGUNTA = "Cual es la politica de devoluciones? Mi correo es " + CORREO


# ===== ADAPTACION A ESTE PROYECTO: el servicio y la supervisión reales =====
@pytest.fixture
def entorno(tmp_path):
    """Índice real en una carpeta temporal + logs reales a un archivo temporal."""
    archivo_logs = tmp_path / "logs.jsonl"
    lr.configurar_logging(archivo=str(archivo_logs), stream=None)
    vectorstore, _ = abrir_indice(str(tmp_path / "indice"), EMBEDDINGS_FALSOS)
    yield vectorstore, archivo_logs
    lr.configurar_logging()  # restaura la consola


def ejecutar_servicio(pregunta, vectorstore):
    """Corre el flujo completo (recuperar, filtrar, generar) y devuelve (respuesta, fuentes)."""
    r = consultar(pregunta, vectorstore, ModeloFalso())
    assert r["estado"] == "ok", f"el servicio termino en estado {r['estado']}"
    return r["respuesta"], r["fuentes"]


def crear_supervision():
    """Devuelve (app, entrada): el grafo de supervisión del Bloque 32 con checkpointer, y su estado inicial."""
    registro = rp.construir_registro()
    app = gs.construir_app(registro)
    return app, {"nombre": lr.NOMBRE_PROMPT, "huella_nueva": registro.versiones[0]["huella"], "aprobado": False}
# ===== FIN DE LA ADAPTACION =====


def test_1_pipeline_sin_excepciones(entorno):
    vectorstore, _ = entorno
    respuesta, _ = ejecutar_servicio(PREGUNTA, vectorstore)
    assert respuesta.strip(), "el servicio devolvio una respuesta vacia"


def test_2_respuesta_cita_fuente(entorno):
    vectorstore, _ = entorno
    respuesta, fuentes = ejecutar_servicio(PREGUNTA, vectorstore)
    assert fuentes, "el servicio no devolvio ninguna fuente"
    assert any(f in respuesta for f in fuentes), "la respuesta no menciona su fuente"


def test_3_logs_sin_contenido_crudo(entorno):
    vectorstore, archivo_logs = entorno
    r = consultar(PREGUNTA, vectorstore, ModeloFalso())
    texto_logs = archivo_logs.read_text(encoding="utf-8") + str(r["auditoria"])
    assert archivo_logs.read_text(encoding="utf-8").strip(), "no se escribio ningun log: la prueba no probaria nada"
    assert CORREO not in texto_logs, "un dato sensible aparece en los logs"
    assert PREGUNTA not in texto_logs, "la consulta completa aparece en los logs"


def test_4_supervision_pausa_y_reanuda():
    app, entrada = crear_supervision()
    config = {"configurable": {"thread_id": "test-gate2"}}
    pausado = app.invoke(entrada, config=config)
    assert "__interrupt__" in pausado, "el grafo no se detuvo en el punto de supervision"
    final = app.invoke(Command(resume=True), config=config)
    assert "__interrupt__" not in final, "el grafo sigue pausado despues de reanudar"
    assert final["aprobado"] is True, "la decision no quedo registrada"
