"""Gate 2 [Bloque S1]: el servicio RAG integrado, de punta a punta.

Une en UN solo punto de entrada las piezas del Módulo 2:
  indexar/reutilizar el índice persistido (U2.5) -> recuperar -> filtrar inyección -> generar con cita
  -> registrar logs con trace_id, tiempos y tokens (U2.7) -> devolver respuesta + fuentes + auditoría.

Reglas del Gate 2 que este archivo hace cumplir (los 4 criterios NO compensables):
  1. Nunca se cae con una excepción sin capturar: un fallo de la API se registra y se devuelve como error controlado.
  2. Toda respuesta generada lleva su pie "Fuentes:"; si el modelo no citó nada, se marca para revisión humana.
  3. Los logs solo guardan longitudes, huellas y conteos: jamás la pregunta ni los documentos.
  4. El punto de supervisión humana vive en grafo_supervision.py (probado en test_gate2.py).

Uso real:
  python src/servicio_rag.py "¿qué pasa si la clave de API es inválida?"
  python src/servicio_rag.py --actualizar      (agrega al índice solo los chunks nuevos o modificados)
"""
import json
import logging
import sys

from corpus_proyecto import DOCUMENTOS
from indexar_corpus import cargar_vectorstore, construir_chunks, indexar_corpus
from logging_rag import (ARCHIVO_LOGS, MENSAJE_SIN_CONTEXTO, configurar_logging, logger,
                         nuevo_trace_id, procesar_consulta, trace_id_var)
from rag_comun import PERSIST_DIR, crear_embeddings

MENSAJE_ERROR = "No pude procesar tu consulta en este momento. Intenta mas tarde."
PREGUNTA_POR_DEFECTO = "¿qué pasa si la clave de API es inválida?"


# ---------------------------------------------------------------- índice persistido e incremental
def abrir_indice(persist_directory=PERSIST_DIR, embeddings=None, documentos=DOCUMENTOS):
    """Reconecta al índice persistido SIN recalcular embeddings. Solo si está vacío lo crea.
    Devuelve (vectorstore, 'indice_reutilizado' | 'indice_creado')."""
    embeddings = embeddings or crear_embeddings()
    vectorstore = cargar_vectorstore(persist_directory, embeddings)
    if vectorstore._collection.count() > 0:
        return vectorstore, "indice_reutilizado"
    vectorstore = indexar_corpus(documentos, persist_directory, embeddings, reconstruir=False)
    return vectorstore, "indice_creado"


def actualizar_indice(vectorstore, documentos):
    """Actualización INCREMENTAL: compara por id de chunk y solo toca lo que cambió.
      - id que no existe            -> se agrega (se calculan embeddings solo para esos chunks)
      - id que existe, texto igual   -> no se toca (no se gasta ni una llamada de embeddings)
      - id que existe, texto distinto -> se actualiza ese chunk
    Limitación: no borra del índice los documentos que desaparecen del corpus."""
    chunks, ids = construir_chunks(documentos)
    existentes = vectorstore.get(ids=ids, include=["documents"])
    previos = dict(zip(existentes["ids"], existentes["documents"]))
    nuevos = [(c, i) for c, i in zip(chunks, ids) if i not in previos]
    cambiados = [(c, i) for c, i in zip(chunks, ids) if i in previos and previos[i] != c.page_content]
    if nuevos:
        vectorstore.add_documents([c for c, _ in nuevos], ids=[i for _, i in nuevos])
    if cambiados:
        vectorstore.update_documents(ids=[i for _, i in cambiados], documents=[c for c, _ in cambiados])
    return {"agregados": len(nuevos), "actualizados": len(cambiados),
            "sin_cambios": len(ids) - len(nuevos) - len(cambiados)}


# ---------------------------------------------------------------- auditoría de una consulta
class _Captura(logging.Handler):
    """Junta, en memoria, los eventos que se escriben durante UNA consulta (así se devuelven en 'auditoria')."""

    def __init__(self):
        super().__init__()
        self.eventos = []

    def emit(self, record):
        datos = dict(getattr(record, "extra_data", {}))
        self.eventos.append({"nivel": record.levelname, "trace_id": trace_id_var.get(), **datos})


def _evento(trace_id, nivel, mensaje, **datos):
    """Escribe un evento propio del servicio con el trace_id de la consulta (que procesar_consulta ya cerró)."""
    token = trace_id_var.set(trace_id)
    try:
        logger.log(nivel, mensaje, extra={"extra_data": datos})
    finally:
        trace_id_var.reset(token)


def _pie_de_fuentes(citas):
    validas = {n: f for n, f in citas.items() if f != "CITA INVALIDA"}
    if not validas:
        return "\n\nFuentes: ninguna citada (respuesta no verificable)", []
    lineas = "\n".join(f"[{n}] {f}" for n, f in sorted(validas.items()))
    return f"\n\nFuentes:\n{lineas}", sorted(set(validas.values()))


# ---------------------------------------------------------------- la consulta
def consultar(pregunta, vectorstore, modelo, k=3):
    """UNA consulta completa. Devuelve un dict con: estado ('ok' | 'sin_contexto' | 'error'), trace_id,
    respuesta (con pie de fuentes), fuentes, citas, n_descartados, requiere_revision, tiempos_ms, tokens
    y auditoria (los eventos de esta consulta, solo longitudes/huellas/conteos). En estado 'error' trae además
    detalle_error (tipo y mensaje de la excepción) para diagnosticar en pantalla; ese texto NO se escribe en los logs."""
    if not isinstance(pregunta, str) or not pregunta.strip():
        raise ValueError("la pregunta no puede estar vacia")

    captura = _Captura()
    logger.addHandler(captura)
    trace_id = nuevo_trace_id()
    try:
        try:
            r = procesar_consulta(pregunta, vectorstore, modelo, k=k, trace_id=trace_id)
        except Exception as error:  # criterio 1: ningún fallo de la API sale como Traceback
            # Solo el TIPO del error: su mensaje podría traer fragmentos del prompt.
            _evento(trace_id, logging.ERROR, "error en el servicio",
                    evento="error_servicio", tipo_error=type(error).__name__)
            # El detalle va SOLO en lo que se devuelve a quien llama (para diagnosticar en pantalla): no se registra.
            return {"estado": "error", "trace_id": trace_id, "respuesta": MENSAJE_ERROR, "fuentes": [],
                    "citas": {}, "n_descartados": 0, "requiere_revision": True,
                    "tiempos_ms": None, "tokens": None, "auditoria": captura.eventos,
                    "detalle_error": f"{type(error).__name__}: {error}"[:500]}

        if r["respuesta"] == MENSAJE_SIN_CONTEXTO:
            return {**r, "estado": "sin_contexto", "fuentes": [], "auditoria": captura.eventos}

        pie, fuentes = _pie_de_fuentes(r["citas"])
        if not fuentes:  # el modelo respondió sin citar nada: indistinguible de una alucinación
            _evento(trace_id, logging.WARNING, "respuesta sin cita valida",
                    evento="respuesta_sin_cita", respuesta_len=len(r["respuesta"]))
            r["requiere_revision"] = True
        return {**r, "estado": "ok", "respuesta": r["respuesta"] + pie, "fuentes": fuentes,
                "auditoria": captura.eventos}
    finally:
        logger.removeHandler(captura)


def main(argv):
    configurar_logging(archivo=ARCHIVO_LOGS)
    try:
        from modelo_langchain import crear_modelo
        embeddings = crear_embeddings()
        vectorstore, estado_indice = abrir_indice(embeddings=embeddings)
        logger.info(estado_indice, extra={"extra_data": {"evento": estado_indice}})
        if "--actualizar" in argv:
            print("Actualizacion incremental:", actualizar_indice(vectorstore, DOCUMENTOS))
            return 0
        pregunta = " ".join(a for a in argv if not a.startswith("--")) or PREGUNTA_POR_DEFECTO
        resultado = consultar(pregunta, vectorstore, crear_modelo())
    except Exception as error:  # configuración o red: se informa y se sale con código 1, sin Traceback
        print(f"Error controlado: {type(error).__name__}: {error}")
        return 1
    print("--- respuesta del servicio ---")
    print(resultado["respuesta"])
    print("\n--- datos de la consulta (sin la respuesta ni la auditoria) ---")
    print(json.dumps({k: v for k, v in resultado.items() if k not in ("auditoria", "respuesta")},
                     ensure_ascii=False, indent=2))
    if resultado["estado"] == "error":
        return 1
    print("Proceso terminado sin errores.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
