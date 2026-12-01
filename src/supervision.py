"""Bloque 23: herramienta de RIESGO ALTO con aprobación humana + registro de decisiones.

derivar_a_abogado "envía" el caso a un abogado: es una acción con efecto en el mundo real que
no se deshace, así que NUNCA se ejecuta sin que una persona diga 's'.
(Aquí la acción real está simulada: solo devuelve un texto. Lo que importa es el patrón.)

Nota: select() sobre stdin funciona en Linux/macOS (tu Ubuntu), no en la consola de Windows.
"""
import select
import sys
from datetime import datetime

from langchain_core.tools import tool

registro_aprobaciones: list[dict] = []


def esperar_aprobacion(mensaje: str, tiempo_limite_segundos: int = 300) -> bool:
    """Pregunta por teclado y espera 's'. Sin respuesta a tiempo -> False (opción SEGURA)."""
    print(mensaje)
    listo, _, _ = select.select([sys.stdin], [], [], tiempo_limite_segundos)
    if not listo:
        return False
    return sys.stdin.readline().strip().lower() == "s"


def registrar_aprobacion(herramienta: str, argumentos: dict, aprobado: bool) -> None:
    """Guarda quién/qué/cuándo: sin este registro no se puede responder '¿quién aprobó esto?'."""
    registro_aprobaciones.append(
        {
            "herramienta": herramienta,
            "argumentos": argumentos,
            "aprobado": aprobado,
            "momento": datetime.now().isoformat(),
        }
    )


@tool
def derivar_a_abogado(numero_caso: str, materia: str) -> str:
    """Deriva un caso a un abogado de la firma. Acción irreversible: requiere aprobación humana
    antes de ejecutarse. Usar solo cuando el usuario pide explícitamente derivar su caso."""
    mensaje = (
        f"El agente quiere derivar el caso {numero_caso} (materia: {materia}) a un abogado. "
        f"¿Aprobar? (s/n): "
    )
    aprobado = esperar_aprobacion(mensaje)
    registrar_aprobacion(
        herramienta="derivar_a_abogado",
        argumentos={"numero_caso": numero_caso, "materia": materia},
        aprobado=aprobado,
    )
    if not aprobado:
        return "Derivación no aprobada por el supervisor humano."
    return f"Caso {numero_caso} derivado a un abogado (materia: {materia})."
