"""Bloque 26: recuperación semántica + prompt dinámico con fuente citada.

construir_prompt SOLO se reconecta al índice (Chroma(persist_directory=...)): nunca re-indexa.
Uso real:  python src/recuperacion.py "¿qué pasa si la clave de API es inválida?"
"""
import sys

from indexar_corpus import cargar_vectorstore
from rag_comun import PERSIST_DIR, PROMPT_TEMPLATE, formatear_contexto


def recuperar(pregunta, vectorstore, k=3):
    return vectorstore.as_retriever(search_kwargs={"k": k}).invoke(pregunta)


def construir_prompt(pregunta, persist_directory=PERSIST_DIR, k=3, embeddings=None, vectorstore=None):
    """Recupera los k chunks más relevantes y arma el prompt con contexto numerado.
    Devuelve (prompt, citas) con citas = {1: 'archivo', 2: ...}."""
    vectorstore = vectorstore or cargar_vectorstore(persist_directory, embeddings)
    chunks = recuperar(pregunta, vectorstore, k)
    contexto, citas = formatear_contexto(chunks)
    return PROMPT_TEMPLATE.format(contexto=contexto, pregunta=pregunta), citas


if __name__ == "__main__":
    pregunta = " ".join(sys.argv[1:]) or "¿qué pasa si la clave de API es inválida?"
    prompt, citas = construir_prompt(pregunta)
    print(prompt)
    print(citas)
