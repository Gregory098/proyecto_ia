"""Gate 2: la rúbrica como código. Promedio ponderado + los 4 criterios NO compensables.

Los puntajes por dimensión son una ESTIMACIÓN HONESTA tuya (autoevaluacion_gate2.json). Los 4 criterios no
compensables, en cambio, NO se declaran a mano: se calculan corriendo test_gate2.py, porque "creo que
cumplo" no es evidencia y "la prueba pasó" sí lo es.

Uso:  python src/rubrica_gate2.py
"""
import json
import os
import subprocess
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ARCHIVO_AUTOEVALUACION = os.path.join(RAIZ, "autoevaluacion_gate2.json")
UMBRAL = 80

PESOS = {
    "pipeline_funcional": 0.25, "recuperacion_citacion": 0.15, "costo_latencia": 0.10,
    "personalizacion": 0.15, "observabilidad": 0.15, "seguridad_gobernanza": 0.20,
}

# prueba de test_gate2.py -> criterio no compensable que verifica
CRITERIOS_NO_COMPENSABLES = {
    "test_1_pipeline_sin_excepciones": "pipeline_corre_de_punta_a_punta",
    "test_2_respuesta_cita_fuente": "respuestas_citan_fuente",
    "test_3_logs_sin_contenido_crudo": "logs_sin_contenido_crudo",
    "test_4_supervision_pausa_y_reanuda": "supervision_humana_funciona",
}


def promedio_ponderado(puntajes, pesos=PESOS):
    return sum(puntajes[d] * pesos[d] for d in pesos)


def evaluar_gate(puntajes, no_compensables_ok, umbral=UMBRAL, pesos=PESOS):
    """Aprueba SOLO si el promedio llega al umbral Y los cuatro criterios están cubiertos."""
    promedio = promedio_ponderado(puntajes, pesos)
    return promedio, promedio >= umbral and no_compensables_ok


def validar_puntajes(puntajes):
    """Cada dimensión de la rúbrica con un número entre 0 y 100 (y ninguna de más ni de menos)."""
    problemas = []
    for dimension in PESOS:
        valor = puntajes.get(dimension)
        if isinstance(valor, bool) or not isinstance(valor, (int, float)) or not 0 <= valor <= 100:
            problemas.append(f"{dimension}: debe ser un número entre 0 y 100")
    problemas += [f"{d}: no es una dimension de la rubrica" for d in puntajes if d not in PESOS]
    return problemas


def ejecutar_no_compensables(raiz=RAIZ):
    """Corre test_gate2.py y devuelve {criterio: True/False}. Un criterio sin resultado cuenta como False."""
    salida = subprocess.run([sys.executable, "-m", "pytest", "test_gate2.py", "-v", "--no-header", "-p", "no:cacheprovider"],
                            cwd=raiz, capture_output=True, text=True).stdout
    resultado = {criterio: False for criterio in CRITERIOS_NO_COMPENSABLES.values()}
    for prueba, criterio in CRITERIOS_NO_COMPENSABLES.items():
        resultado[criterio] = f"::{prueba} PASSED" in salida
    return resultado


if __name__ == "__main__":
    with open(ARCHIVO_AUTOEVALUACION, encoding="utf-8") as f:
        datos = json.load(f)
    problemas = validar_puntajes(datos["puntajes"])
    if problemas:
        sys.exit("autoevaluacion_gate2.json con problemas:\n- " + "\n- ".join(problemas))
    print(f"suma de pesos: {sum(PESOS.values()):.1f}")
    for dimension, peso in PESOS.items():
        print(f"{datos['puntajes'][dimension]:>5}  x {peso:.2f}  {dimension}: {datos['justificacion'][dimension]}")
    criterios = ejecutar_no_compensables()
    print()
    for criterio, ok in criterios.items():
        print(("OK    " if ok else "FALLA ") + criterio)
    promedio, aprueba = evaluar_gate(datos["puntajes"], all(criterios.values()))
    print(f"\npromedio: {promedio:.1f}  (umbral {UMBRAL})  no compensables OK? {all(criterios.values())}"
          f"  -> aprobaría? {aprueba}")
