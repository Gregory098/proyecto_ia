"""Bloque 17: revisión cualitativa guiada. TÚ eres el juez; el script solo te muestra los casos.

Elige los 5 peores y los 5 mejores por F1, te muestra referencia y respuesta lado a lado,
y te pide los 3 criterios de la rúbrica (s / n / p = sí / no / parcialmente) + una nota
OBLIGATORIA explicando por qué. Guarda en revision_manual.json y revision_manual.py,
caso a caso (puedes parar con Ctrl+C y reanudar).

Uso:  python src/revisar_muestra.py
"""
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
RESULTADOS = RAIZ / "resultados_metricas.json"
SALIDA_JSON = RAIZ / "revision_manual.json"
SALIDA_PY = RAIZ / "revision_manual.py"
OPCIONES = {"s": "si", "n": "no", "p": "parcialmente"}

PREGUNTAS = [
    ("correccion_factual", "¿Todo dato verificable (fechas, nombres, cifras) coincide con la referencia?"),
    ("completitud", "¿Cubre todo lo importante de la referencia?"),
    ("contradiccion", "¿Afirma lo CONTRARIO de algo de la referencia (aunque sea por una negación)?"),
]


def elegir_muestra(resultados: list[dict]) -> list[dict]:
    ordenados = sorted(resultados, key=lambda r: r["f1"])
    if len(ordenados) >= 10:
        muestra = ordenados[:5] + ordenados[-5:]
    else:  # pocos casos: evita duplicados
        k = max(1, len(ordenados) // 2)
        muestra = ordenados[:k] + [r for r in ordenados[-k:] if r not in ordenados[:k]]
    return muestra


def preguntar(texto: str, validas=("s", "n", "p")) -> str:
    while True:
        r = input(f"  {texto} [s/n/p]: ").strip().lower()
        if r in validas:
            return OPCIONES[r]
        print("  Responde s (sí), n (no) o p (parcialmente).")


def main() -> None:
    resultados = json.loads(RESULTADOS.read_text(encoding="utf-8"))
    muestra = elegir_muestra(resultados)
    revisados = json.loads(SALIDA_JSON.read_text(encoding="utf-8")) if SALIDA_JSON.exists() else []
    hechos = {r["consulta"] for r in revisados}
    pendientes = [c for c in muestra if c["consulta"] not in hechos]
    print(f"Muestra: {len(muestra)} casos ({len(revisados)} ya revisados, {len(pendientes)} pendientes).")

    for i, caso in enumerate(pendientes, start=1):
        print("\n" + "=" * 70)
        print(f"Caso {len(revisados) + 1}/{len(muestra)}   F1 = {caso['f1']:.2f}")
        print(f"Consulta   : {caso['consulta']}")
        print(f"Referencia : {caso['referencia']}")
        print(f"Respuesta  : {caso['respuesta']}")
        print("-" * 70)
        entrada = {"consulta": caso["consulta"], "f1": round(caso["f1"], 2)}
        for clave, pregunta in PREGUNTAS:
            entrada[clave] = preguntar(pregunta)
        nota = ""
        while not nota:
            nota = input("  Nota (POR QUÉ, en una frase; obligatoria): ").strip()
        entrada["nota"] = nota
        revisados.append(entrada)
        SALIDA_JSON.write_text(json.dumps(revisados, indent=2, ensure_ascii=False), encoding="utf-8")
        SALIDA_PY.write_text(
            "# Generado por src/revisar_muestra.py\nrevision_manual = " + repr(revisados).replace("}, {", "},\n    {") + "\n",
            encoding="utf-8",
        )

    print(f"\nListo: {len(revisados)} casos en {SALIDA_JSON.name} y {SALIDA_PY.name}")


if __name__ == "__main__":
    main()
