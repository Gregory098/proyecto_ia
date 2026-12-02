"""Bloque 30 [Core]: método de decisión + esqueleto del documento decision_personalizacion.md.

Las respuestas que se pueden MEDIR se calculan solas (no se escriben a mano):
  - problema_de_formato_o_tono  <- resultado_formato.json (lo genera src/medir_formato.py)
  - dataset_grande_y_de_calidad <- cuántos ejemplos etiquetados tiene src/dataset_tuning.py (>= 200)
Las que dependen de un hecho tuyo quedan arriba, con su evidencia, para que las confirmes.

Uso:  python src/decision.py            (genera decision_personalizacion.md)
      python src/decision.py --sensibilidad   (cambia una respuesta a la vez y mira qué pasa)
"""
import json
import os
import sys

ARCHIVO_DOC = "decision_personalizacion.md"
ARCHIVO_MEDICION = "resultado_formato.json"
MINIMO_DATASET = 200  # umbral de la guía del curso (no es un valor oficial de la API)

# ---- Respuestas que dependen de un HECHO tuyo: confírmalas o corrígelas ----
INFORMACION_CAMBIA_SEGUIDO = False
EVIDENCIA_INFORMACION = ("Las tres categorías (pregunta, queja, sugerencia) y los valores de urgencia "
                         "son fijos; el clasificador no consulta ningún documento que cambie.")
PRESUPUESTO_LIMITADO_O_ITERAR_RAPIDO = True
EVIDENCIA_PRESUPUESTO = ("Necesito ver el efecto de un cambio en menos de un día: el proyecto avanza "
                         "por unidades y cada intento de entrenamiento tarda de minutos a horas. "
                         "Además, la cuota de mi clave de API ya se agotó durante la medición "
                         "(GoogleRateLimitError).")
NECESITA_MULTIPLES_VARIANTES = False
EVIDENCIA_VARIANTES = "Un solo clasificador sirve a todo el sistema de enrutamiento."


def recomendar_estrategia(respuestas: dict) -> tuple[dict, list[str]]:
    """Suma puntos por técnica y devuelve TODAS las empatadas (no esconde los empates)."""
    puntos = {"RAG": 0, "Fine-tuning completo": 0, "PEFT": 0}
    if respuestas["informacion_cambia_seguido"]:
        puntos["RAG"] += 3
    if respuestas["problema_de_formato_o_tono"]:
        puntos["PEFT"] += 2
        puntos["Fine-tuning completo"] += 1
    if respuestas["dataset_grande_y_de_calidad"]:
        puntos["Fine-tuning completo"] += 2
        puntos["PEFT"] += 1
    if respuestas["presupuesto_limitado_o_iterar_rapido"]:
        puntos["RAG"] += 2
        puntos["PEFT"] += 1
    if respuestas["necesita_multiples_variantes"]:
        puntos["PEFT"] += 2
    maximo = max(puntos.values())
    ganadoras = [tecnica for tecnica, p in puntos.items() if p == maximo]
    return puntos, ganadoras


def generar_esqueleto_decision(problema, puntos, ganadoras, evidencia=()):
    empate = len(ganadoras) > 1
    lineas = ["# Decision de personalizacion", "", "## 1. El problema", problema, "",
              "## 2. Resultado del metodo de decision"]
    for tecnica, p in sorted(puntos.items(), key=lambda x: -x[1]):
        lineas.append(f"- {tecnica}: {p} puntos")
    if empate:
        lineas += ["", f"**Empate entre: {', '.join(ganadoras)}**"]
    if evidencia:
        lineas += ["", "Evidencia de cada respuesta:"] + [f"- {e}" for e in evidencia]
    lineas += ["", "## 3. Tecnica elegida y por que"]
    if empate:
        lineas.append("[COMPLETAR: el puntaje no resolvio el empate solo -- "
                      "justifica aqui con criterio propio]")
    else:
        lineas.append(f"[COMPLETAR: por que {ganadoras[0]} responde mejor a este caso]")
    lineas += ["", "## 4. Que necesitarias para ejecutarla",
               "[COMPLETAR: corpus faltante, o cantidad de ejemplos etiquetados que faltan]"]
    return "\n".join(lineas)


def analisis_sensibilidad(respuestas: dict, ganadoras_base: list[str]) -> list[str]:
    """Cambia UNA respuesta a la vez y dice si cambia el resultado (guía: 'Cómo se prueba' 2)."""
    salida = []
    for clave in respuestas:
        variante = dict(respuestas)
        variante[clave] = not variante[clave]
        _, ganadoras_v = recomendar_estrategia(variante)
        cambio = "CAMBIA" if set(ganadoras_v) != set(ganadoras_base) else "igual"
        salida.append(f"{clave} -> {variante[clave]}: {ganadoras_v} [{cambio}]")
    return salida


def leer_medicion(ruta: str = ARCHIVO_MEDICION) -> dict:
    if not os.path.exists(ruta):
        raise SystemExit(f"Falta {ruta}. Ejecuta primero: python src/medir_formato.py")
    with open(ruta, encoding="utf-8") as f:
        medicion = json.load(f)
    if medicion.get("errores_llamada", 0) > 0:
        raise SystemExit("La medición tiene llamadas caídas por la API: vuelve a ejecutar "
                         "python src/medir_formato.py hasta que respondan las 20.")
    return medicion


def construir_respuestas(medicion: dict, num_ejemplos: int) -> tuple[dict, list[str]]:
    respuestas = {
        "informacion_cambia_seguido": INFORMACION_CAMBIA_SEGUIDO,
        "problema_de_formato_o_tono": bool(medicion["hay_problema_de_formato"]),
        "dataset_grande_y_de_calidad": num_ejemplos >= MINIMO_DATASET,
        "presupuesto_limitado_o_iterar_rapido": PRESUPUESTO_LIMITADO_O_ITERAR_RAPIDO,
        "necesita_multiples_variantes": NECESITA_MULTIPLES_VARIANTES,
    }
    evidencia = [
        f"informacion_cambia_seguido = {INFORMACION_CAMBIA_SEGUIDO}: {EVIDENCIA_INFORMACION}",
        f"problema_de_formato_o_tono = {respuestas['problema_de_formato_o_tono']}: "
        f"{medicion['fallos_formato']} de {medicion.get('respondidas', medicion['total'])} respuestas del modelo base no cumplieron "
        f"el formato JSON ({medicion['porcentaje_fallos']} %; umbral {medicion['umbral_fallos']} o más).",
        f"dataset_grande_y_de_calidad = {respuestas['dataset_grande_y_de_calidad']}: "
        f"hay {num_ejemplos} ejemplos etiquetados y el mínimo del curso es {MINIMO_DATASET}.",
        f"presupuesto_limitado_o_iterar_rapido = {PRESUPUESTO_LIMITADO_O_ITERAR_RAPIDO}: {EVIDENCIA_PRESUPUESTO}",
        f"necesita_multiples_variantes = {NECESITA_MULTIPLES_VARIANTES}: {EVIDENCIA_VARIANTES}",
    ]
    return respuestas, evidencia


PROBLEMA = ("El clasificador de mensajes de soporte de enrutamiento.py no siempre devuelve una "
            "estructura consistente; el modelo ya sabe distinguir preguntas, quejas y sugerencias, "
            "lo que debe garantizarse es la salida (un JSON con categoria y urgencia).")

if __name__ == "__main__":
    from dataset_tuning import examples

    medicion = leer_medicion()
    respuestas, evidencia = construir_respuestas(medicion, len(examples))
    puntos, ganadoras = recomendar_estrategia(respuestas)
    print(puntos)
    print("candidatas:", ganadoras)

    if "--sensibilidad" in sys.argv:
        print("\nSensibilidad (una respuesta cambiada a la vez):")
        for linea in analisis_sensibilidad(respuestas, ganadoras):
            print(" ", linea)
        sys.exit(0)

    if os.path.exists(ARCHIVO_DOC):
        with open(ARCHIVO_DOC, encoding="utf-8") as f:
            if "[COMPLETAR" not in f.read():
                raise SystemExit(f"{ARCHIVO_DOC} ya está completo: no lo sobrescribo.")
    with open(ARCHIVO_DOC, "w", encoding="utf-8") as f:
        f.write(generar_esqueleto_decision(PROBLEMA, puntos, ganadoras, evidencia))
    print(f"\n{ARCHIVO_DOC} generado. Completa a mano las secciones 3 y 4.")
