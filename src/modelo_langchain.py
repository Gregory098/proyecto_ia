"""Fábrica del modelo de LangChain.

Por qué una función y no una variable global: así los módulos se pueden importar
(y probar con mocks) SIN tener una API key, y el modelo solo se crea cuando de
verdad se va a usar.
"""
import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI


def crear_modelo(temperature: float = 0.0, nombre: str | None = None) -> ChatGoogleGenerativeAI:
    """Crea el modelo leyendo GEMINI_API_KEY (y GEMINI_MODEL, opcional) desde .env.

    temperature=0  -> respuestas casi idénticas (ideal para clasificar/extraer).
    temperature~1  -> más variedad (ideal para redactar borradores).
    timeout/max_retries: una demora se vuelve excepción real, que with_fallbacks sí captura.
    """
    load_dotenv()
    clave = os.getenv("GEMINI_API_KEY")
    if not clave:
        raise ValueError("Falta GEMINI_API_KEY. Defínela en tu archivo .env")
    return ChatGoogleGenerativeAI(
        model=nombre or os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
        api_key=clave,
        temperature=temperature,
        timeout=30,
        max_retries=2,
    )
