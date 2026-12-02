"""Bloque 30 (evidencia para el método de decisión): ¿el modelo ACTUAL mantiene el formato?

La guía pide, para responder 'problema_de_formato_o_tono', tomar 20 respuestas reales, revisarlas
con criterios fijos y contar incumplimientos (3 o más = 15 % o más => True).  Este script hace
exactamente eso, con el modelo base y SIN fine-tuning, usando 20 mensajes distintos de los del
dataset de entrenamiento (así, si algún día entrenas, no mides con los mismos ejemplos).

Criterio estricto: la respuesta CRUDA debe ser JSON válido tal cual (sin limpiar markdown ni
espacios) con exactamente las claves 'categoria' y 'urgencia' y valores de la lista permitida.

Uso (hace 20 llamadas reales a la API):  python src/medir_formato.py
"""
import json
import time
from collections import Counter

CATEGORIAS = ("pregunta", "queja", "sugerencia")
URGENCIAS = ("alta", "media", "baja")
UMBRAL_FALLOS = 3  # criterio de la guía: 3 o más de 20 (15 %) => hay problema de formato

PROMPT = (
    "Clasifica el siguiente mensaje de soporte. Responde únicamente con un objeto JSON con las "
    "claves 'categoria' (pregunta, queja o sugerencia) y 'urgencia' (alta, media o baja).\n\n"
    "Mensaje: {mensaje}"
)

# (mensaje, categoría esperada). Etiquetadas ANTES de probar; ninguna repite el dataset.
MUESTRA_MEDICION = [
    ("¿Puedo cambiar el correo con el que me registré?", "pregunta"),
    ("¿Qué diferencia hay entre una ficha y un informe de caso?", "pregunta"),
    ("¿Cómo descargo el comprobante de mi pago?", "pregunta"),
    ("¿Hasta qué hora atienden los abogados derivados?", "pregunta"),
    ("¿Se pueden subir documentos escaneados en formato JPG?", "pregunta"),
    ("¿Mis datos quedan guardados si cierro la cuenta?", "pregunta"),
    ("¿Cómo sé si mi caso ya fue derivado a un abogado?", "pregunta"),
    ("Llevo una semana esperando respuesta y nadie me contesta, es inaceptable.", "queja"),
    ("El botón de enviar no hace nada y perdí todo lo que había escrito.", "queja"),
    ("Me siguen llegando correos de cobro aunque cancelé el plan hace un mes.", "queja"),
    ("La aplicación está muy lenta desde la última actualización.", "queja"),
    ("¿Hasta cuándo van a tener caído el módulo de pagos? Necesito pagar hoy.", "queja"),
    ("El PDF de mi ficha sale con las tildes rotas, así no puedo presentarlo.", "queja"),
    ("Sería excelente poder adjuntar varios documentos de una sola vez.", "sugerencia"),
    ("Recomiendo agregar una guía con los trámites más comunes.", "sugerencia"),
    ("Podrían mostrar una barra de progreso mientras se procesa el caso.", "sugerencia"),
    ("Me gustaría poder compartir mi ficha con un familiar.", "sugerencia"),
    ("Sugiero que el recordatorio de plazos llegue también por WhatsApp.", "sugerencia"),
    ("Estaría genial una versión de la app para tablet.", "sugerencia"),
    ("Ojalá agreguen un buscador dentro del historial de consultas.", "sugerencia"),
]


def evaluar_respuesta(texto: str) -> dict:
    """Revisa UNA respuesta cruda. Devuelve {'cumple': bool, 'motivo': str|None, 'categoria': str|None}."""
    crudo = texto if isinstance(texto, str) else ""
    if crudo.lstrip().startswith("```"):
        return {"cumple": False, "motivo": "envuelto en markdown", "categoria": None}
    try:
        datos = json.loads(crudo)
    except (json.JSONDecodeError, TypeError):
        return {"cumple": False, "motivo": "no es JSON valido", "categoria": None}
    if not isinstance(datos, dict):
        return {"cumple": False, "motivo": "no es un objeto JSON", "categoria": None}
    if set(datos) != {"categoria", "urgencia"}:
        return {"cumple": False, "motivo": "claves distintas a las esperadas", "categoria": None}
    if datos["categoria"] not in CATEGORIAS or datos["urgencia"] not in URGENCIAS:
        return {"cumple": False, "motivo": "valor fuera de la lista permitida", "categoria": None}
    return {"cumple": True, "motivo": None, "categoria": datos["categoria"]}


def medir(invocar, muestra=MUESTRA_MEDICION, pausa_segundos: float = 0.0,
          reintentos: int = 2, espera_reintento: float = 0.0) -> dict:
    """Corre `invocar(mensaje) -> str` sobre la muestra y resume. `invocar` se inyecta para poder
    probarlo sin red; en la corrida real llama al modelo.

    Un error de la LLAMADA (cuota, red) NO es un fallo de formato: se reintenta y, si persiste, se
    cuenta aparte como 'errores_llamada'. Mezclarlos inflaría el porcentaje con algo que no mide
    el comportamiento del modelo."""
    detalle = []
    for i, (mensaje, esperada) in enumerate(muestra):
        crudo, error_final = "", None
        for intento in range(reintentos + 1):
            try:
                crudo = invocar(PROMPT.format(mensaje=mensaje))
                error_final = None
                break
            except Exception as error:
                error_final = type(error).__name__
                if intento < reintentos and espera_reintento:
                    time.sleep(espera_reintento)
        if error_final:
            r = {"cumple": None, "motivo": f"error de la llamada: {error_final}", "categoria": None}
        else:
            r = evaluar_respuesta(crudo)
        detalle.append({"mensaje": mensaje, "esperada": esperada, "respuesta_cruda": crudo, **r})
        if pausa_segundos and i < len(muestra) - 1:
            time.sleep(pausa_segundos)
    errores = [d for d in detalle if d["cumple"] is None]
    respondidas = [d for d in detalle if d["cumple"] is not None]
    fallos = [d for d in respondidas if not d["cumple"]]
    validas = [d for d in respondidas if d["cumple"]]
    aciertos = sum(1 for d in validas if d["categoria"] == d["esperada"])
    return {
        "total": len(detalle),
        "respondidas": len(respondidas),
        "errores_llamada": len(errores),
        "fallos_formato": len(fallos),
        "porcentaje_fallos": round(100 * len(fallos) / len(respondidas), 1) if respondidas else 0.0,
        "motivos": dict(Counter(d["motivo"] for d in fallos)),
        "categoria_correcta_entre_validas": f"{aciertos}/{len(validas)}",
        "umbral_fallos": UMBRAL_FALLOS,
        "hay_problema_de_formato": len(fallos) >= UMBRAL_FALLOS,
        "detalle": detalle,
    }


if __name__ == "__main__":
    import sys

    from modelo_langchain import crear_modelo

    modelo = crear_modelo(temperature=0.0)

    def invocar(prompt: str) -> str:
        contenido = modelo.invoke(prompt).content
        if isinstance(contenido, str):
            return contenido
        # Gemini 3.x puede devolver una lista de bloques [{"type": "text", "text": "..."}]
        return "".join(b.get("text", "") if isinstance(b, dict) else str(b) for b in contenido)

    resumen = medir(invocar, pausa_segundos=3.0, reintentos=2, espera_reintento=15.0)
    with open("resultado_formato.json", "w", encoding="utf-8") as f:
        json.dump(resumen, f, ensure_ascii=False, indent=2)
    print(f"{resumen['fallos_formato']} de {resumen['respondidas']} respuestas no cumplen el formato "
          f"({resumen['porcentaje_fallos']} %). Umbral de la guía: {UMBRAL_FALLOS} o más.")
    if resumen["errores_llamada"]:
        print(f"OJO: {resumen['errores_llamada']} llamadas fallaron por la API y NO cuentan como "
              "fallo de formato. Vuelve a ejecutar para tener las 20 respuestas.")
    print("Motivos:", resumen["motivos"] or "ninguno")
    print("Categoría correcta entre las válidas:", resumen["categoria_correcta_entre_validas"])
    print("-> problema_de_formato_o_tono =", resumen["hay_problema_de_formato"])
    print("Detalle guardado en resultado_formato.json")
    sys.exit(0)
