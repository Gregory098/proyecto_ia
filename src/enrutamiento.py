"""Bloques 19 y 20: clasificar -> bifurcar según el tipo de entrada -> manejar fallos.

Flujo:  mensaje --clasificar--> {pregunta | queja | sugerencia} --ruta--> respuesta
Seguridad: cada ruta tiene with_fallbacks y toda la chain va dentro de un try/except.

Uso real:  python src/enrutamiento.py
"""
import logging

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import (
    RunnableBranch,
    RunnableLambda,
    RunnablePassthrough,
)

logger = logging.getLogger(__name__)

PLANTILLA_CLASIFICACION = PromptTemplate.from_template(
    "Clasifica el siguiente mensaje de soporte en una sola palabra: pregunta, queja o "
    "sugerencia. Responde solo con esa palabra.\n\n{mensaje}"
)
TEXTO_PREGUNTA = "Responde esta pregunta técnica con precisión:\n\n{mensaje}"
TEXTO_QUEJA = (
    "Responde a esta queja con empatía, reconociendo el problema antes de ofrecer una "
    "solución:\n\n{mensaje}"
)
TEXTO_SUGERENCIA = (
    "Agradece esta sugerencia y explica cómo se evaluará dentro del producto:\n\n{mensaje}"
)

MENSAJE_RESPALDO = "Gracias por tu mensaje. Un miembro de nuestro equipo te va a responder pronto."
MENSAJE_FALLO_TOTAL = "No pudimos procesar tu mensaje en este momento. Intenta de nuevo más tarde."

respuesta_generica = RunnableLambda(lambda x: MENSAJE_RESPALDO)


# ---------- Bloque 1: clasificación ----------
def construir_paso_clasificacion(modelo):
    """El modelo puede devolver 'Queja', 'queja.' o ' Queja \\n': se normaliza antes de comparar."""
    return (
        PLANTILLA_CLASIFICACION
        | modelo
        | StrOutputParser()
        | (lambda texto: texto.strip().lower())
    )


# ---------- Bloque 2: las rutas (cada una con un prompt realmente distinto) ----------
def _ruta(texto_plantilla: str, modelo):
    return PromptTemplate.from_template(texto_plantilla) | modelo | StrOutputParser()


def construir_rutas(modelo) -> dict:
    return {
        "pregunta": _ruta(TEXTO_PREGUNTA, modelo),
        "queja": _ruta(TEXTO_QUEJA, modelo),
        "sugerencia": _ruta(TEXTO_SUGERENCIA, modelo),
    }


# ---------- Bloque 3: la bifurcación ----------
def construir_cadena_con_enrutamiento(
    paso_clasificacion, cadena_queja=None, cadena_sugerencia=None, cadena_pregunta=None
):
    """Recibe todo como parámetro para poder inyectar mocks en las pruebas.
    Las rutas que no se pasen quedan como RunnablePassthrough (nunca se ejecutan si no se eligen)."""
    cadena_queja = RunnablePassthrough() if cadena_queja is None else cadena_queja
    cadena_sugerencia = RunnablePassthrough() if cadena_sugerencia is None else cadena_sugerencia
    cadena_pregunta = RunnablePassthrough() if cadena_pregunta is None else cadena_pregunta

    bifurcacion = RunnableBranch(
        (lambda x: x["categoria"] == "queja", cadena_queja),
        (lambda x: x["categoria"] == "sugerencia", cadena_sugerencia),
        cadena_pregunta,  # ruta por defecto: cualquier categoría desconocida cae aquí
    )
    # assign() agrega "categoria" SIN perder "mensaje" (las rutas lo necesitan en su prompt)
    return RunnablePassthrough.assign(categoria=paso_clasificacion) | bifurcacion


# ---------- Bloque 20: manejo de errores ----------
def construir_cadena_queja_segura(cadena_queja, alternativas=()):
    """Protege la ruta: si falla, prueba cada alternativa en orden y al final el texto fijo."""
    return cadena_queja.with_fallbacks([*alternativas, respuesta_generica])


def procesar_mensaje_seguro(cadena, mensaje: str) -> str:
    """Red de seguridad final: ningún fallo deja al usuario sin respuesta, y TODO queda registrado."""
    try:
        return cadena.invoke({"mensaje": mensaje})
    except Exception:
        logger.exception("Error procesando mensaje")  # guarda el traceback completo
        return MENSAJE_FALLO_TOTAL


def construir_flujo_completo(modelo, modelo_secundario=None):
    """Ensambla todo: clasificación + 3 rutas protegidas con fallbacks."""
    rutas = construir_rutas(modelo)
    alternativas_queja = []
    if modelo_secundario is not None:
        alternativas_queja.append(_ruta(TEXTO_QUEJA, modelo_secundario))
    return construir_cadena_con_enrutamiento(
        paso_clasificacion=construir_paso_clasificacion(modelo),
        cadena_queja=construir_cadena_queja_segura(rutas["queja"], alternativas_queja),
        cadena_sugerencia=rutas["sugerencia"].with_fallbacks([respuesta_generica]),
        cadena_pregunta=rutas["pregunta"].with_fallbacks([respuesta_generica]),
    )


if __name__ == "__main__":
    import os

    from modelo_langchain import crear_modelo

    logging.basicConfig(level=logging.INFO)
    secundario = crear_modelo(nombre=os.getenv("GEMINI_MODEL_SECUNDARIO", "gemini-2.5-flash-lite"))
    flujo = construir_flujo_completo(crear_modelo(temperature=0), secundario)
    for texto in [
        "¿Cómo cambio mi contraseña?",
        "La app se cierra cada vez que subo una foto.",
        "Estaría bueno que la app tuviera modo oscuro.",
    ]:
        print(f"\n> {texto}\n{procesar_mensaje_seguro(flujo, texto)}")
