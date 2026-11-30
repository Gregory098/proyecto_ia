"""Apoyo para escribir docs/limites_metrica.md con EVIDENCIA de tu propia revisión.

Cruza resultados_metricas.json con revision_manual.json y te muestra:
  - falsos positivos: F1 alto pero con problema real (error factual, contradicción u omisión)
  - falsos negativos: F1 bajo pero la respuesta era correcta y completa (paráfrasis, etc.)
Cada hallazgo de tu documento debería poder rastrearse hasta uno de estos casos.

Uso:  python src/resumen_revision.py
"""
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
UMBRAL_ALTO = 0.6
UMBRAL_BAJO = 0.5

rev = json.loads((RAIZ / "revision_manual.json").read_text(encoding="utf-8"))
res = {r["consulta"]: r for r in json.loads((RAIZ / "resultados_metricas.json").read_text(encoding="utf-8"))}


def problema(r: dict) -> bool:
    return r["correccion_factual"] == "no" or r["contradiccion"] == "si" or r["completitud"] == "no"


def correcta(r: dict) -> bool:
    return r["correccion_factual"] == "si" and r["completitud"] == "si" and r["contradiccion"] == "no"


print(f"Casos revisados: {len(rev)}\n")
print("FALSOS POSITIVOS (F1 >= %.1f pero con problema):" % UMBRAL_ALTO)
for r in rev:
    if r["f1"] >= UMBRAL_ALTO and problema(r):
        print(f"  f1={r['f1']:.2f}  {r['consulta']}\n    respuesta: {res[r['consulta']]['respuesta']}\n    nota: {r['nota']}")
print("\nFALSOS NEGATIVOS (F1 < %.1f pero la respuesta era correcta):" % UMBRAL_BAJO)
for r in rev:
    if r["f1"] < UMBRAL_BAJO and correcta(r):
        print(f"  f1={r['f1']:.2f}  {r['consulta']}\n    respuesta: {res[r['consulta']]['respuesta']}\n    nota: {r['nota']}")
print("\nConteo de la rúbrica:")
for clave in ("correccion_factual", "completitud", "contradiccion"):
    cuenta = {}
    for r in rev:
        cuenta[r[clave]] = cuenta.get(r[clave], 0) + 1
    print(f"  {clave}: {cuenta}")
