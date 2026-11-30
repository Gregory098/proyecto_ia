"""Actividad Bloque 15: 3 respuestas REALES, coincidencia sobre texto crudo vs procesado.

Uso:  python src/ejemplo_antes_despues.py
"""
from cliente import consultar_modelo
from pipeline_texto import procesar_texto

CASOS = [
    ("¿Qué es Python?", "Python es un lenguaje de programación interpretado."),
    ("¿Cuál es la capital de Chile?", "La capital de Chile es Santiago."),
    ("¿Cuántos bits tiene un byte?", "Un byte tiene 8 bits."),
]
SISTEMA = "Responde en una sola oración breve y directa, en español."


def coincidencia(tokens_ref: list[str], tokens_resp: list[str]) -> float:
    """Proporción de palabras DISTINTAS de la referencia que aparecen en la respuesta."""
    if not tokens_ref:
        return 0.0
    return len(set(tokens_ref) & set(tokens_resp)) / len(set(tokens_ref))


if __name__ == "__main__":
    for i, (consulta, referencia) in enumerate(CASOS, start=1):
        respuesta = consultar_modelo(consulta, SISTEMA)
        pct_crudo = coincidencia(referencia.split(), respuesta.split())  # SIN pipeline
        pct_proc = coincidencia(procesar_texto(referencia), procesar_texto(respuesta))  # CON pipeline
        print(f"\n[Caso {i}] {consulta}")
        print(f"  Referencia: {referencia}")
        print(f"  Respuesta : {respuesta}")
        print(f"[Caso {i}] Coincidencia texto crudo:      {pct_crudo:.1%}")
        print(f"[Caso {i}] Coincidencia texto procesado:  {pct_proc:.1%}")
