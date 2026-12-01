"""Bloques 21 y 22: herramientas de RIESGO BAJO (solo leen o calculan) para el agente.

Dos reglas que hacen que el agente elija bien:
  1. El docstring dice CUÁNDO usar la herramienta (el modelo lo lee para decidir).
  2. Siempre devuelven str y capturan sus errores: el agente recibe una "observación"
     con la que puede seguir razonando, en vez de una excepción que rompe el ciclo.

IMPORTANTE: los textos de PROCEDIMIENTOS son datos de ejemplo del curso (orientación general),
no asesoría jurídica.
"""
from langchain_core.tools import tool
from pydantic import BaseModel, Field

PROCEDIMIENTOS = {
    "despido": (
        "Orientación general: tras un despido, el plazo para reclamar ante el juzgado laboral "
        "es de 60 días hábiles desde la separación. Conviene reunir contrato, liquidaciones y "
        "carta de despido (si existe) y consultar con un abogado cuanto antes."
    ),
    "horas extra": (
        "Orientación general: las horas extra pactadas por escrito se pagan con un recargo "
        "del 50% sobre el sueldo convenido. Conviene reunir contrato, registro de asistencia "
        "y liquidaciones de sueldo."
    ),
    "finiquito": (
        "Orientación general: el finiquito debe constar por escrito y firmarse ante un "
        "ministro de fe. Antes de firmar conviene revisar cada ítem que se descuenta o paga."
    ),
}


@tool
def buscar_procedimiento(tema: str) -> str:
    """Busca orientación general sobre un procedimiento o trámite legal conocido (por ejemplo
    despido, horas extra o finiquito). Usar cuando el usuario pregunta cómo funciona un trámite,
    qué plazo existe o qué documentos reunir. No sirve para cálculos de dinero."""
    try:
        tema_normalizado = tema.strip().lower()
        for clave, texto in PROCEDIMIENTOS.items():
            if clave in tema_normalizado:
                return texto
        return f"No hay información registrada sobre '{tema}'. Derivar a un abogado."
    except Exception as error:  # una herramienta nunca debe romper el ciclo del agente
        return f"Error al buscar el procedimiento: {error}"


class ArgumentosIndemnizacion(BaseModel):
    anios_servicio: int = Field(
        ge=0,
        description="Años completos de servicio del trabajador, por ejemplo 4.",
    )
    remuneracion_mensual: float = Field(
        gt=0,
        description="Última remuneración mensual bruta en pesos, por ejemplo 800000.",
    )
    tope_anios: int = Field(
        default=11,
        description="Máximo de años que se consideran en la estimación (por defecto 11).",
    )


@tool("calcular_indemnizacion_anios_servicio", args_schema=ArgumentosIndemnizacion)
def calcular_indemnizacion(
    anios_servicio: int, remuneracion_mensual: float, tope_anios: int = 11
) -> str:
    """Estima de forma simplificada la indemnización por años de servicio: un mes de
    remuneración por cada año, con tope de años. Usar cuando el usuario pregunta cuánto dinero
    podría corresponderle por años trabajados. No considera otras indemnizaciones."""
    try:
        anios_considerados = min(anios_servicio, tope_anios)
        monto = anios_considerados * remuneracion_mensual
        return (
            f"Estimación simplificada: {anios_considerados} año(s) x ${remuneracion_mensual:,.0f} "
            f"= ${monto:,.0f}. Es una orientación, no un cálculo legal definitivo."
        )
    except Exception as error:
        return f"Error al calcular la indemnización: {error}"


HERRAMIENTAS_BAJO_RIESGO = [buscar_procedimiento, calcular_indemnizacion]
