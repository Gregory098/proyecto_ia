"""Bloque 23: guardar la traza de decisión del agente y marcar patrones sospechosos.

verbose=True imprime la traza en la consola, pero se pierde al cerrar el programa.
registrar_traza la guarda como una línea JSON por interacción en trazas_agente.jsonl.

Gate 2 (gobernanza): la traza ya NO guarda el contenido crudo (pregunta, argumentos, observaciones ni
respuesta), porque un cliente puede escribir datos personales en su relato. Guarda lo necesario para
auditar: qué herramientas se usaron, en qué orden, y la longitud y huella (hash) de cada texto.
"""
import json
from datetime import datetime, timezone

from logging_rag import huella

ARCHIVO_TRAZAS = "trazas_agente.jsonl"


def registrar_traza(
    session_id: str, entrada: str, resultado: dict, archivo: str = ARCHIVO_TRAZAS
) -> None:
    """Guarda cómo decidió el agente SIN guardar el texto: herramienta usada, nombres de los argumentos
    (no sus valores), y longitud + huella de la pregunta, de cada observación y de la respuesta.
    Si resultado no trae intermediate_steps, 'acciones' queda vacía en vez de fallar."""
    salida = str(resultado["output"])
    registro = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "session_id": session_id,
        "entrada_len": len(entrada),
        "entrada_huella": huella(entrada),
        "acciones": [
            {
                "herramienta": accion.tool,
                "argumentos_claves": sorted(accion.tool_input) if isinstance(accion.tool_input, dict) else [],
                "observacion_len": len(str(observacion)),
            }
            for accion, observacion in resultado.get("intermediate_steps", [])
        ],
        "respuesta_final_len": len(salida),
        "respuesta_final_huella": huella(salida),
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
