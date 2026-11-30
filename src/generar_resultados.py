"""Bloque 16/17: genera respuestas reales, calcula métricas y guarda resultados_metricas.json.

Uso:  python src/generar_resultados.py          (reanuda si se cortó a la mitad)
      python src/generar_resultados.py --rehacer (borra lo anterior y empieza de cero)

Guarda DENTRO del ciclo: si falla la red o la cuota a mitad de camino, no pierdes
lo ya generado (y no pagas dos veces por las mismas consultas).
"""
import json
import sys
from pathlib import Path

import cliente
from cliente import consultar_modelo
from metricas import calcular_metricas, resumir_metricas
from casos_evaluacion import CASOS, SISTEMA

RAIZ = Path(__file__).resolve().parent.parent
ARCHIVO = RAIZ / "resultados_metricas.json"


def guardar(resultados: list[dict]) -> None:
    with open(ARCHIVO, "w", encoding="utf-8") as f:
        json.dump(resultados, f, indent=2, ensure_ascii=False)


def main() -> None:
    resultados: list[dict] = []
    if ARCHIVO.exists() and "--rehacer" not in sys.argv:
        resultados = json.loads(ARCHIVO.read_text(encoding="utf-8"))
        print(f"Reanudando: {len(resultados)} casos ya guardados.")
    hechos = {r["consulta"] for r in resultados}

    for consulta, referencia in CASOS:
        if consulta in hechos:
            continue
        try:
            respuesta = consultar_modelo(consulta, SISTEMA)
        except (RuntimeError, ValueError) as error:
            print(f"Se detuvo en '{consulta}': {error}\nLo ya generado quedó guardado; vuelve a ejecutar para continuar.")
            break
        metricas = calcular_metricas(referencia, respuesta)
        resultados.append({"consulta": consulta, "referencia": referencia, "respuesta": respuesta, **metricas})
        guardar(resultados)  # guardado incremental
        print(f"[{len(resultados)}/{len(CASOS)}] f1={metricas['f1']:.2f}  {consulta}")

    print(f"\nCasos guardados: {len(resultados)} -> {ARCHIVO.name}")
    print("Resumen:", {k: round(v, 3) for k, v in resumir_metricas(resultados).items()})
    print("Costo estimado de la sesión: $%.5f" % cliente.costo_total_sesion)
    print("\nLos 3 peores por F1:")
    for r in sorted(resultados, key=lambda r: r["f1"])[:3]:
        print(f"  {r['f1']:.2f}  {r['consulta']}")


if __name__ == "__main__":
    main()
