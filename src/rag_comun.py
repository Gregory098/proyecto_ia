"""Piezas compartidas del flujo RAG (Bloques 24-28): rutas, embeddings, prompt y citas.

Dos decisiones de diseño que evitan errores clásicos:
  * La carpeta del índice es una RUTA ABSOLUTA anclada al repositorio. Una ruta relativa ("vectorstore/")
    crea en silencio un índice vacío si ejecutas el script desde otra carpeta.
  * El modelo de embeddings es el MISMO para indexar y para consultar (mezclar modelos rompe el índice).
"""
import os
import re

from dotenv import load_dotenv
from langchain_google_genai import GoogleGenerativeAIEmbeddings

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PERSIST_DIR = os.path.join(RAIZ, "vectorstore")
COLECCION = "corpus_lex_innova"      # nombre explícito: evita "colecciones fantasma" (default 'langchain')
MODELO_EMBEDDINGS = "models/gemini-embedding-001"

PROMPT_TEMPLATE = """Responde la pregunta usando SOLO el contexto de abajo. Cita la \
fuente de cada afirmacion con su numero entre corchetes, como [1]. Si el contexto no \
alcanza para responder, dilo explicitamente en vez de inventar.

Contexto:
{contexto}

Pregunta: {pregunta}
Respuesta:"""


def crear_embeddings():
    """Embeddings reales de Gemini. Falla con un mensaje claro si falta la clave."""
    load_dotenv()
    clave = os.getenv("GEMINI_API_KEY")
    if not clave:
        raise ValueError("Falta GEMINI_API_KEY. Defínela en tu archivo .env")
    return GoogleGenerativeAIEmbeddings(
        model=os.getenv("GEMINI_EMBEDDING_MODEL", MODELO_EMBEDDINGS), api_key=clave
    )


def formatear_contexto(chunks_recuperados):
    """Devuelve (contexto numerado para el prompt, mapa {numero: fuente} para reconstruir citas)."""
    lineas, citas = [], {}
    for i, doc in enumerate(chunks_recuperados, start=1):
        citas[i] = doc.metadata.get("fuente", "desconocida")
        lineas.append(f"[{i}] {doc.page_content}")
    return "\n\n".join(lineas), citas


def extraer_citas(respuesta: str, citas: dict) -> dict:
    """Mapea cada [N] de la respuesta a su fuente. Un número que no existe en el contexto
    (el modelo puede inventarlo, p. ej. [99]) se marca como inválido en vez de romper."""
    numeros = sorted({int(n) for n in re.findall(r"\[(\d+)\]", respuesta)})
    return {n: citas.get(n, "CITA INVALIDA") for n in numeros}
