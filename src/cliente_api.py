"""Piezas del Gate 1: armar la petición y extraer el texto de la respuesta.

El envío (enviar_peticion) vive en cliente.py desde la Unidad 2.1.
"""


def armar_peticion(pregunta: str, system_instruction: str = "", response_schema: dict | None = None) -> dict:
    """Arma el cuerpo JSON que espera la API REST de Gemini (generateContent)."""
    cuerpo: dict = {"contents": [{"role": "user", "parts": [{"text": pregunta}]}]}
    if system_instruction:
        cuerpo["systemInstruction"] = {"parts": [{"text": system_instruction}]}
    if response_schema:
        cuerpo["generationConfig"] = {
            "responseMimeType": "application/json",
            "responseSchema": response_schema,
        }
    return cuerpo


def extraer_texto(respuesta: dict) -> str:
    """Saca el texto generado desde la respuesta JSON de la API."""
    try:
        return respuesta["candidates"][0]["content"]["parts"][0]["text"]
    except (KeyError, IndexError, TypeError) as error:
        raise ValueError(f"Respuesta con formato inesperado: {error}") from error
