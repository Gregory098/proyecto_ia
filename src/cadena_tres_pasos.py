"""Bloque 18: chain de tres pasos aplicada a tu proyecto (triage jurídico).

Un relato largo y desordenado de un cliente pasa por tres pasos, cada uno con UNA
responsabilidad, y la salida de cada uno alimenta al siguiente:

  1. extraer_hechos   : relato        -> hechos relevantes (sin opinar)
  2. analizar_materia : hechos        -> materia probable + datos que faltan preguntar
  3. formatear_ficha  : análisis      -> ficha en viñetas para el abogado

Uso real:  python src/cadena_tres_pasos.py
"""
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate

PLANTILLA_EXTRACCION = PromptTemplate.from_template(
    "Lee el siguiente relato de un cliente y devuelve solo los hechos relevantes, "
    "uno por línea, sin interpretarlos ni dar opinión jurídica:\n\n{relato}"
)
PLANTILLA_ANALISIS = PromptTemplate.from_template(
    "A partir de estos hechos, indica en dos líneas: (1) la materia jurídica más probable "
    "(laboral, familia, civil, penal, consumidor u otra) con una razón breve, y (2) qué datos "
    "importantes faltaría preguntarle al cliente:\n\n{hechos}"
)
PLANTILLA_FICHA = PromptTemplate.from_template(
    "Convierte este análisis en una ficha de viñetas markdown de máximo 5 líneas, sin "
    "introducción. Última línea exacta: 'Orientación preliminar, no constituye asesoría "
    "jurídica.'\n\n{analisis}"
)


def construir_cadena(modelo):
    """Arma la chain SIN ejecutarla. Recibe el modelo como parámetro para poder
    reemplazarlo por un mock en las pruebas."""
    paso_extraccion = PLANTILLA_EXTRACCION | modelo | StrOutputParser()
    paso_analisis = PLANTILLA_ANALISIS | modelo | StrOutputParser()
    paso_ficha = PLANTILLA_FICHA | modelo | StrOutputParser()
    return (
        paso_extraccion
        | (lambda hechos: {"hechos": hechos})      # str -> dict con la clave que espera el paso 2
        | paso_analisis
        | (lambda analisis: {"analisis": analisis})  # str -> dict con la clave que espera el paso 3
        | paso_ficha
    )


RELATO_EJEMPLO = (
    "Hola, trabajo hace 4 años en una tienda y ayer mi jefe me dijo que no vuelva más, "
    "sin carta ni nada. Llevo meses con atrasos en el pago de horas extra. Mi contrato es "
    "indefinido. No sé si me corresponde alguna indemnización y tengo miedo de quedarme "
    "sin ingresos porque tengo dos hijos."
)

if __name__ == "__main__":
    from modelo_langchain import crear_modelo

    cadena = construir_cadena(crear_modelo(temperature=0))
    print(cadena.invoke({"relato": RELATO_EJEMPLO}))
