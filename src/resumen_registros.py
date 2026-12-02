"""Lee registros_latencia_costo.jsonl y resume latencia por etapa, tokens y costo ESTIMADO.

La tarifa es REFERENCIAL (la misma convención de la Unidad 2.1): no es el cobro real. Para cifras
reales, pásala por argumento con la tarifa vigente del modelo (documentación oficial de Gemini).

Uso:  python src/resumen_registros.py [tarifa_entrada_x1000] [tarifa_salida_x1000]
"""
import json
import sys

TARIFA_ENTRADA_X1000 = 0.002  # USD por 1000 tokens de entrada (referencia)
TARIFA_SALIDA_X1000 = 0.002   # USD por 1000 tokens de salida (referencia)


def calcular_costo(tokens_entrada, tokens_salida, tarifa_entrada_x1000, tarifa_salida_x1000):
    return (tokens_entrada / 1000) * tarifa_entrada_x1000 + (tokens_salida / 1000) * tarifa_salida_x1000


def leer_registros(archivo="registros_latencia_costo.jsonl"):
    with open(archivo, encoding="utf-8") as f:
        return [json.loads(linea) for linea in f if linea.strip()]


def resumir(registros, tarifa_entrada=TARIFA_ENTRADA_X1000, tarifa_salida=TARIFA_SALIDA_X1000):
    filas = []
    for r in registros:
        t = r.get("tokens") or {}
        entrada, salida = t.get("input_tokens"), t.get("output_tokens")
        costo = calcular_costo(entrada, salida, tarifa_entrada, tarifa_salida) if entrada is not None else None
        # registros nuevos traen pregunta_huella; los anteriores al Gate 2 traían el texto en "pregunta"
        etiqueta = r.get("pregunta_huella") or "(registro antiguo)"
        filas.append({"k": r["k"], "consulta": etiqueta, "input_tokens": entrada, "output_tokens": salida,
                      "embed_y_busqueda_ms": r["tiempos_ms"]["embed_y_busqueda"],
                      "generacion_ms": r["tiempos_ms"]["generacion"], "total_ms": r["tiempo_total_ms"],
                      "costo_estimado_usd": costo})
    return filas


if __name__ == "__main__":
    ta = float(sys.argv[1]) if len(sys.argv) > 1 else TARIFA_ENTRADA_X1000
    ts = float(sys.argv[2]) if len(sys.argv) > 2 else TARIFA_SALIDA_X1000
    for f in resumir(leer_registros(), ta, ts):
        costo = "n/d" if f["costo_estimado_usd"] is None else f"${f['costo_estimado_usd']:.6f}"
        print(f"k={f['k']} in={f['input_tokens']} out={f['output_tokens']} "
              f"embed+busq={f['embed_y_busqueda_ms']} ms gen={f['generacion_ms']} ms "
              f"total={f['total_ms']} ms costo~{costo}  consulta={f['consulta']}")
    print(f"(tarifas referenciales por 1000 tokens: entrada={ta}, salida={ts})")
