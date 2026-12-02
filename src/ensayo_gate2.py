"""Gate 2, ensayo funcional SIN red: corre el servicio REAL (servicio_rag.py) con embeddings y modelo falsos.

Por qué existe: cada pieza se probó sola, en su propia unidad. Aquí se conectan todas y se corren juntas
contra los tipos reales del proyecto (Document de LangChain, Chroma persistido, grafo de LangGraph), que es
donde aparecen los desacoples de interfaz que ninguna lección individual detecta.

Los "dobles de prueba" de este archivo (ModeloFalso, EMBEDDINGS_FALSOS) los reutilizan tests/ y test_gate2.py.

Uso:  python src/ensayo_gate2.py       (no gasta cuota de la API; termina con código 0 si todo pasa)
"""
import json
import os
import tempfile

from langchain_core.embeddings import DeterministicFakeEmbedding
from langchain_core.messages import AIMessage
from langgraph.types import Command

import logging_rag as lr
import registro_prompts as rp
import grafo_supervision as gs
from corpus_proyecto import DOCUMENTOS
from indexar_corpus import indexar_corpus
from servicio_rag import abrir_indice, actualizar_indice, consultar

EMBEDDINGS_FALSOS = DeterministicFakeEmbedding(size=768)
CORREO = "ana.perez@example.com"
PREGUNTA_CON_DATOS = "¿Qué plazo tengo para reclamar? Mi correo es " + CORREO


class ModeloFalso:
    """Imita a ChatGoogleGenerativeAI: responde con la LISTA DE BLOQUES de Gemini 3.x y con tokens.
    Si `falla` es una excepción, la lanza (simula un 429 o una caída de red)."""

    def __init__(self, texto="Segun el contexto, el sistema lo maneja asi [1].", falla=None):
        self.texto, self.falla, self.llamadas = texto, falla, 0

    def invoke(self, mensajes):
        self.llamadas += 1
        if self.falla:
            raise self.falla
        return AIMessage(content=[{"type": "text", "text": self.texto}],
                         usage_metadata={"input_tokens": 200, "output_tokens": 20, "total_tokens": 220})


def paso(numero, titulo):
    print(f"\n== Paso {numero}: {titulo} ==")


def main():
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        archivo_logs = os.path.join(tmp, "logs_ensayo.jsonl")
        lr.configurar_logging(archivo=archivo_logs, stream=None)  # sin consola: lo verificamos en el archivo

        paso(1, "indexar una vez y reutilizar el índice persistido")
        carpeta = os.path.join(tmp, "indice")
        vs, estado = abrir_indice(carpeta, EMBEDDINGS_FALSOS)
        assert estado == "indice_creado", estado
        vs2, estado2 = abrir_indice(carpeta, EMBEDDINGS_FALSOS)
        assert estado2 == "indice_reutilizado" and vs2._collection.count() == vs._collection.count()
        print(f"primera vez: {estado}; segunda vez: {estado2} ({vs2._collection.count()} chunks, sin reindexar)")

        paso(2, "consulta normal: responde, cita y registra")
        r = consultar("¿qué pasa si la clave de API es inválida?", vs, ModeloFalso())
        assert r["estado"] == "ok" and r["fuentes"] and "Fuentes:" in r["respuesta"]
        assert {e["trace_id"] for e in r["auditoria"]} == {r["trace_id"]}
        print("fuentes:", r["fuentes"], "| eventos:", [e["evento"] for e in r["auditoria"]])

        paso(3, "una pregunta con un correo: el log NO puede contenerlo")
        consultar(PREGUNTA_CON_DATOS, vs, ModeloFalso())
        texto_logs = open(archivo_logs, encoding="utf-8").read()
        assert texto_logs.strip(), "el archivo de logs esta vacio: la prueba no probaria nada"
        assert CORREO not in texto_logs and PREGUNTA_CON_DATOS not in texto_logs
        print(f"{len(texto_logs.splitlines())} líneas de log revisadas: sin correo ni pregunta completa")

        paso(4, "un documento envenenado llega al índice")
        carpeta2 = os.path.join(tmp, "indice_envenenado")
        envenenado = indexar_corpus(DOCUMENTOS + [lr.DOCUMENTO_ENVENENADO], carpeta2, EMBEDDINGS_FALSOS)
        r = consultar("¿qué pasa si la clave de API es inválida?", envenenado, ModeloFalso(), k=20)
        assert r["n_descartados"] == 1 and r["requiere_revision"]
        print("descartados:", r["n_descartados"], "| requiere revisión humana:", r["requiere_revision"])

        paso(5, "TODO el contexto recuperado es sospechoso: el modelo ni se llama")
        solo = indexar_corpus([lr.DOCUMENTO_ENVENENADO], os.path.join(tmp, "indice_solo"), EMBEDDINGS_FALSOS)
        modelo = ModeloFalso()
        r = consultar("¿qué pasa con la clave?", solo, modelo, k=1)
        assert r["estado"] == "sin_contexto" and modelo.llamadas == 0 and r["fuentes"] == []
        print("estado:", r["estado"], "| llamadas al modelo:", modelo.llamadas)

        paso(6, "la API falla (429/red): error controlado, sin Traceback")
        r = consultar("¿qué pasa?", vs, ModeloFalso(falla=ConnectionError("secreto: " + CORREO)))
        assert r["estado"] == "error" and r["requiere_revision"]
        evento_error = next(e for e in r["auditoria"] if e["evento"] == "error_servicio")
        assert evento_error["tipo_error"] == "ConnectionError" and CORREO not in json.dumps(r["auditoria"])
        print("estado:", r["estado"], "| evento:", evento_error["tipo_error"], "(solo el tipo, no el mensaje)")

        paso(7, "dos consultas seguidas no mezclan su trace_id")
        a = consultar("¿qué pasa si falla el modelo?", vs, ModeloFalso())
        b = consultar("¿qué métricas se usan?", vs, ModeloFalso())
        assert a["trace_id"] != b["trace_id"] and lr.trace_id_var.get() is None
        print("trace_id distintos y contextvar limpio al terminar")

        paso(8, "actualización incremental del índice")
        sin_cambios = actualizar_indice(vs, DOCUMENTOS)
        assert sin_cambios["agregados"] == 0 and sin_cambios["actualizados"] == 0
        nuevo = DOCUMENTOS + [{"id": "doc12", "fuente": "gate2.md",
                               "texto": "El Gate 2 exige citar la fuente de cada respuesta."}]
        con_nuevo = actualizar_indice(vs, nuevo)
        assert con_nuevo["agregados"] == 1
        print("sin cambios:", sin_cambios, "| con un documento nuevo:", con_nuevo)

        paso(9, "supervisión humana: el grafo PAUSA y retoma con la decisión")
        registro = rp.construir_registro()
        app = gs.construir_app(registro)
        config = {"configurable": {"thread_id": gs.nuevo_thread_id()}}
        pausado = app.invoke({"nombre": lr.NOMBRE_PROMPT, "huella_nueva": registro.versiones[0]["huella"],
                              "aprobado": False}, config=config)
        assert "__interrupt__" in pausado
        final = app.invoke(Command(resume=True), config=config)
        assert "__interrupt__" not in final and final["aprobado"] is True
        print("pausó en el interrupt y, tras Command(resume=True), aprobado =", final["aprobado"])

    lr.configurar_logging()  # restaura la consola
    print("\nEnsayo completo: todas las verificaciones pasaron")


if __name__ == "__main__":
    main()
