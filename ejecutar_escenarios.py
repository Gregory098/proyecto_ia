"""Ejecuta los escenarios por el camino de un usuario real.

Uso (desde la raiz, con la composicion levantada):
    python ejecutar_escenarios.py                  # por la interfaz (8080)
    python ejecutar_escenarios.py --destino api    # directo a la API (8000)
    python ejecutar_escenarios.py --dos-veces      # repite y compara
Termina con codigo 0 solo si todos los escenarios se cumplen.
"""
import json
import sys
import time

import httpx2

from escenarios import ESCENARIOS

DESTINOS = {
    "interfaz": "http://127.0.0.1:8080",
    "api": "http://127.0.0.1:8000",
}
RUTAS = {"interfaz": "/enviar", "api": "/casos"}


def enviar(base, escenario, destino):
    """Hace la peticion por el camino que corresponda al destino."""
    cuerpo = {
        "relato": escenario["relato"],
        "tipo_cliente": escenario["tipo_cliente"],
    }
    return httpx2.post(base + RUTAS[destino], json=cuerpo, timeout=10)


def evaluar(escenario, respuesta):
    """Devuelve los motivos por los que no se cumple (vacia: pasa)."""
    motivos = []
    if respuesta.status_code != escenario["estado"]:
        motivos.append(
            f"estado {respuesta.status_code}, se esperaba {escenario['estado']}"
        )
    try:
        datos = respuesta.json()
    except ValueError:
        datos = {}
    if not isinstance(datos, dict):
        datos = {}
    # Se busca en el JSON con sus tildes, sin importar como lo serialice
    # quien reenvie la respuesta.
    texto = json.dumps(datos, ensure_ascii=False) if datos else respuesta.text
    for esperado in escenario.get("contiene", []):
        if esperado not in texto:
            motivos.append(f"falta {esperado!r}")
    for prohibido in escenario.get("no_contiene", []):
        if prohibido in texto:
            motivos.append(f"no debia aparecer {prohibido!r}")
    for campo in ("materia", "urgencia", "fuentes"):
        if campo in escenario and datos.get(campo) != escenario[campo]:
            motivos.append(
                f"{campo} {datos.get(campo)!r}, se esperaba {escenario[campo]!r}"
            )
    return motivos


def correr(destino="interfaz"):
    """Ejecuta todos los escenarios; devuelve un resultado por cada uno."""
    base = DESTINOS[destino]
    resultados = []
    for e in ESCENARIOS:
        inicio = time.perf_counter()
        try:
            respuesta = enviar(base, e, destino)
            motivos = evaluar(e, respuesta)
            estado = respuesta.status_code
        except httpx2.HTTPError as error:
            motivos = [f"sin respuesta: {type(error).__name__}"]
            estado = 0
        ms = round((time.perf_counter() - inicio) * 1000)
        resultados.append(
            {
                "id": e["id"],
                "categoria": e["categoria"],
                "estado": estado,
                "ms": ms,
                "motivos": motivos,
                "descripcion": e["descripcion"],
            }
        )
    return resultados


def imprimir(resultados):
    for r in resultados:
        marca = "PASA " if not r["motivos"] else "FALLA"
        print(
            f"{marca} {r['id']} {r['categoria']:<16} {r['estado']:>3} "
            f"{r['ms']:>4} ms  {r['descripcion']}"
        )
        for motivo in r["motivos"]:
            print(f"  -> {motivo}")
    cumplidos = sum(1 for r in resultados if not r["motivos"])
    print(f"\n{cumplidos} de {len(resultados)} escenarios cumplidos")
    return cumplidos == len(resultados)


def firma(resultados):
    """Lo que debe repetirse igual en dos corridas: estado y motivos."""
    return [(r["id"], r["estado"], tuple(r["motivos"])) for r in resultados]


if __name__ == "__main__":
    destino = "interfaz"
    if "--destino" in sys.argv:
        destino = sys.argv[sys.argv.index("--destino") + 1]
    primera = correr(destino)
    todo_bien = imprimir(primera)
    if "--dos-veces" in sys.argv:
        igual = firma(primera) == firma(correr(destino))
        print(
            "Segunda corrida: "
            + ("mismos resultados" if igual else "RESULTADOS DISTINTOS")
        )
        todo_bien = todo_bien and igual
    sys.exit(0 if todo_bien else 1)
