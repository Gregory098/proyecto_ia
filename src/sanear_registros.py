"""Gate 2: limpia registros ANTIGUOS (anteriores al Gate 2) que guardaron la pregunta en texto plano.

registros_latencia_costo.jsonl de la Unidad 2.5 tiene una clave "pregunta" con el texto. Este script la
reemplaza por pregunta_len y pregunta_huella (los mismos campos que escribe ahora registro_rag.py) y deja
intactas todas las mediciones (tiempos, tokens, k...), así no hay que repetir las llamadas a la API.
Es idempotente: correrlo dos veces no cambia nada la segunda vez.

Uso:  python src/sanear_registros.py [archivo]      (por defecto registros_latencia_costo.jsonl)
"""
import json
import sys

from logging_rag import huella


def sanear_registro(registro: dict) -> dict:
    if "pregunta" not in registro:
        return registro
    limpio = dict(registro)
    texto = str(limpio.pop("pregunta"))
    limpio["pregunta_len"] = len(texto)
    limpio["pregunta_huella"] = huella(texto)
    return limpio


def sanear_archivo(archivo: str) -> int:
    """Reescribe el archivo y devuelve cuántas líneas se modificaron."""
    with open(archivo, encoding="utf-8") as f:
        lineas = [l for l in f.read().splitlines() if l.strip()]
    nuevas, modificadas = [], 0
    for linea in lineas:
        try:
            registro = json.loads(linea)
        except json.JSONDecodeError:
            nuevas.append(linea)  # una línea que no es JSON no se toca
            continue
        limpio = sanear_registro(registro) if isinstance(registro, dict) else registro
        modificadas += limpio is not registro
        nuevas.append(json.dumps(limpio, ensure_ascii=False))
    with open(archivo, "w", encoding="utf-8") as f:
        f.write("\n".join(nuevas) + ("\n" if nuevas else ""))
    return modificadas


if __name__ == "__main__":
    ruta = sys.argv[1] if len(sys.argv) > 1 else "registros_latencia_costo.jsonl"
    try:
        n = sanear_archivo(ruta)
    except FileNotFoundError:
        sys.exit(f"No existe {ruta}. Corre el script desde la carpeta del proyecto.")
    print(f"{n} registro(s) saneado(s) en {ruta}")
