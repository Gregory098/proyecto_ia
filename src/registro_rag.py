"""Bloque 28 [Core]: mide latencia POR ETAPA y tokens REALES de cada consulta RAG, y los registra.

Etapas: embed_y_busqueda (red + local), generacion (red; casi siempre la más lenta).
Cada consulta agrega una línea JSON a registros_latencia_costo.jsonl (formato JSON Lines).
Gate 2: el registro ya NO guarda el texto de la pregunta, solo su longitud y huella (gobernanza).

Uso real:  python src/registro_rag.py            (3 preguntas con k=3 y 1 con k=6)
"""
import json
import time
from contextlib import contextmanager
from datetime import datetime, timezone

from agente_con_herramientas import texto_de
from indexar_corpus import cargar_vectorstore
from logging_rag import huella
from modelo_langchain import crear_modelo
from rag_comun import PERSIST_DIR, PROMPT_TEMPLATE, extraer_citas, formatear_contexto

ARCHIVO_REGISTROS = "registros_latencia_costo.jsonl"


@contextmanager
def medir(tiempos, etapa):
    inicio = time.perf_counter()  # perf_counter: no lo afectan los cambios de reloj del sistema
    yield
    tiempos[etapa] = time.perf_counter() - inicio


def registrar_consulta(pregunta, vectorstore=None, chat_model=None, k=3, persist_directory=PERSIST_DIR):
    """Corre UNA consulta RAG completa midiendo cada etapa. vectorstore y chat_model se pueden
    inyectar (así se prueba sin red)."""
    tiempos = {}
    chat_model = chat_model or crear_modelo()
    with medir(tiempos, "embed_y_busqueda"):
        vectorstore = vectorstore or cargar_vectorstore(persist_directory)
        chunks = vectorstore.as_retriever(search_kwargs={"k": k}).invoke(pregunta)
        contexto, citas = formatear_contexto(chunks)
        prompt = PROMPT_TEMPLATE.format(contexto=contexto, pregunta=pregunta)
    with medir(tiempos, "generacion"):
        respuesta = chat_model.invoke(prompt)

    texto = texto_de(respuesta.content)
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "pregunta_len": len(pregunta),
        "pregunta_huella": huella(pregunta),
        "k": k,
        "tiempos_ms": {etapa: round(s * 1000, 2) for etapa, s in tiempos.items()},
        "tiempo_total_ms": round(sum(tiempos.values()) * 1000, 2),
        "tokens": dict(respuesta.usage_metadata) if respuesta.usage_metadata else None,
        "fuentes_recuperadas": [citas[i] for i in sorted(citas)],
        "citas_en_respuesta": extraer_citas(texto, citas),
    }


def guardar_registro(registro, archivo=ARCHIVO_REGISTROS):
    with open(archivo, "a", encoding="utf-8") as f:
        f.write(json.dumps(registro, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    vectorstore = cargar_vectorstore()
    modelo = crear_modelo()
    corridas = [
        ("¿qué pasa si la clave de API es inválida?", 3),
        ("¿cómo se calcula cuánto cuesta cada llamada?", 3),
        ("¿qué hace el sistema si falla el modelo en una ruta?", 3),
        ("¿qué hace el sistema si falla el modelo en una ruta?", 6),  # misma pregunta, k distinto
    ]
    for pregunta, k in corridas:
        registro = registrar_consulta(pregunta, vectorstore=vectorstore, chat_model=modelo, k=k)
        guardar_registro(registro)
        print(json.dumps(registro, indent=2, ensure_ascii=False))
