"""Bloque 23: guardar la traza de decisión del agente y marcar patrones sospechosos.

verbose=True imprime la traza en la consola, pero se pierde al cerrar el programa.
registrar_traza la guarda como una línea JSON por interacción en trazas_agente.jsonl.
"""
import json
from datetime import datetime, timezone

ARCHIVO_TRAZAS = "trazas_agente.jsonl"


def registrar_traza(
    session_id: str, entrada: str, resultado: dict, archivo: str = ARCHIVO_TRAZAS
) -> None:
    """Guarda qué se preguntó, qué herramientas usó el agente (con qué argumentos) y qué respondió.
    Si resultado no trae intermediate_steps, 'acciones' queda vacía en vez de fallar."""
    registro = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "session_id": session_id,
        "entrada": entrada,
        "acciones": [
            {
                "herramienta": accion.tool,
                "argumentos": accion.tool_input,
                "observacion": observacion,
            }
            for accion, observacion in resultado.get("intermediate_steps", [])
        ],
        "respuesta_final": resultado["output"],
    }
    with open(archivo, "a", encoding="utf-8") as f:
        f.write(json.dumps(registro, ensure_ascii=False) + "\n")


def marcar_repeticiones_sospechosas(archivo: str = ARCHIVO_TRAZAS) -> list[str]:
    """Marca sesiones donde la MISMA herramienta se invocó dos veces seguidas: candidatas a
    revisar a mano, no una conclusión. Devuelve los mensajes (y también los imprime)."""
    try:
        with open(archivo, encoding="utf-8") as f:
            registros = [json.loads(linea) for linea in f if linea.strip()]
    except FileNotFoundError:
        mensaje = f"No se encontró '{archivo}'. Corre el agente al menos una vez."
        print(mensaje)
        return []

    marcas = []
    for registro in registros:
        herramientas = [a["herramienta"] for a in registro.get("acciones", [])]
        for i in range(1, len(herramientas)):
            if herramientas[i] == herramientas[i - 1]:
                marcas.append(
                    f"Revisar: {registro['session_id']} usó '{herramientas[i]}' dos veces seguidas"
                )
                break
    for marca in marcas:
        print(marca)
    return marcas
