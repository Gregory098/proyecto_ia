"""Cliente modular de consumo de la API de Gemini (Unidad 2.1).

Interfaz pública: consultar_modelo(). Por dentro: clasificación de errores,
reintento con backoff exponencial + jitter, y registro de costo por operación.
"""
import os
import time
import random
from typing import Callable, Any

import requests
from dotenv import load_dotenv

from cliente_api import armar_peticion, extraer_texto  # del Gate 1

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
URL = (
    "https://generativelanguage.googleapis.com/v1beta/models/"
    f"{GEMINI_MODEL}:generateContent"
)
# La clave va en un header (no en la URL): así no queda en logs ni tracebacks.
headers = {"Content-Type": "application/json", "x-goog-api-key": GEMINI_API_KEY or ""}


def _es_api_key_invalida(respuesta) -> bool:
    """Gemini responde 400 (no 401) cuando la API key es inválida: hay que mirar el cuerpo."""
    if respuesta.status_code != 400:
        return False
    try:
        texto = respuesta.text
    except Exception:
        return False
    return isinstance(texto, str) and ("API_KEY_INVALID" in texto or "API key not valid" in texto)


def enviar_peticion(cuerpo: dict) -> dict:
    """Única función que habla con el proveedor y traduce HTTP -> excepciones.

    401/403 o 400 con API key inválida -> ValueError   (no se reintenta: lo corriges tú)
    429, 5xx, red/time -> TimeoutError (temporal: sí se reintenta)
    """
    try:
        respuesta = requests.post(URL, json=cuerpo, headers=headers, timeout=10)
    except (requests.exceptions.Timeout, requests.exceptions.ConnectionError):
        raise TimeoutError("No se pudo contactar al proveedor. Puede ser momentáneo.")

    if respuesta.status_code in (401, 403) or _es_api_key_invalida(respuesta):
        raise ValueError("Credencial inválida o sin permiso. Revisa tu GEMINI_API_KEY.")
    if respuesta.status_code == 429 or respuesta.status_code >= 500:
        raise TimeoutError("El proveedor no pudo procesar la petición. Hay que esperar y reintentar.")

    respuesta.raise_for_status()
    return respuesta.json()


def con_reintento(
    funcion: Callable[[], Any],
    intentos: int = 3,
    espera_base: float = 2,
    espera_maxima: float = 30,
) -> Any:
    """Reintenta SOLO ante TimeoutError, con backoff exponencial, techo y jitter."""
    for intento in range(1, intentos + 1):
        try:
            return funcion()
        except TimeoutError:
            if intento == intentos:
                raise
            espera = min(espera_base * (2 ** (intento - 1)), espera_maxima)
            espera_con_jitter = espera + random.uniform(0, espera * 0.1)
            print(f"Intento {intento} de {intentos} falló. Reintentando en {espera_con_jitter:.1f}s...")
            time.sleep(espera_con_jitter)


COSTO_POR_1000_TOKENS = 0.002  # referencial, ajusta según el modelo que uses
costo_total_sesion = 0.0


def registrar_costo(respuesta: dict) -> float:
    """Calcula y acumula el costo estimado de una operación exitosa."""
    global costo_total_sesion
    uso = respuesta.get("usageMetadata", {})
    total_tokens = uso.get("totalTokenCount", 0)
    costo_estimado = (total_tokens / 1000) * COSTO_POR_1000_TOKENS
    costo_total_sesion += costo_estimado
    print(f"Operación: {total_tokens} tokens, costo estimado: ${costo_estimado:.5f} (acumulado: ${costo_total_sesion:.5f})")
    return costo_estimado


def consultar_modelo(pregunta: str, system_instruction: str = "") -> str:
    """Interfaz pública: pregunta -> texto. Esconde reintentos, errores y costo."""
    cuerpo = armar_peticion(pregunta, system_instruction)
    try:
        respuesta = con_reintento(lambda: enviar_peticion(cuerpo))
    except TimeoutError:
        raise RuntimeError("El servicio no respondió tras varios intentos. Intenta más tarde.")
    registrar_costo(respuesta)
    return extraer_texto(respuesta)


if __name__ == "__main__":
    print(consultar_modelo("¿Cuál es la capital de Chile?"))
    print(f"Costo acumulado de la sesión: ${costo_total_sesion:.5f}")
