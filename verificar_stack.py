"""Levanta la composicion, la prueba de punta a punta y la apaga (7 comprobaciones)."""
import json
import subprocess
import sys

import httpx2

from casos import CASOS, ejecutar_caso

API = "http://127.0.0.1:8000"
INTERFAZ = "http://127.0.0.1:8080"
RELATO = "Me despidieron ayer sin pagarme el finiquito ni las vacaciones pendientes."


def compose(*args):
    r = subprocess.run(["docker", "compose", *args], capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


def ultima_linea(texto):
    lineas = [ln for ln in texto.splitlines() if ln.strip()]
    return lineas[-1][:150] if lineas else "sin mensaje"


def configuracion_valida():
    codigo, texto = compose("config", "--quiet")
    if codigo != 0:
        return False, ultima_linea(texto)
    return True, "compose.yaml es valido"


def arranca():
    codigo, texto = compose("up", "-d", "--build", "--wait", "--wait-timeout", "120")
    if codigo != 0:
        return False, ultima_linea(texto)
    return True, "docker compose up --wait termino sin errores"


def servicios_sanos():
    _, texto = compose("ps", "--format", "json")
    filas = [json.loads(ln) for ln in texto.splitlines() if ln]
    estados = {f["Service"]: f["Health"] or f["State"] for f in filas}
    ok = bool(estados) and set(estados.values()) == {"healthy"}
    return ok, f"servicios: {estados}"


def api_responde():
    r = httpx2.get(API + "/salud", timeout=5)
    return r.status_code == 200, f"GET {API}/salud -> {r.json()}"


def casos_pasan():
    # Se ejecuta antes que la interfaz para que los casos partan con el registro vacio.
    with httpx2.Client(base_url=API, timeout=10) as cliente:
        resultados = [ejecutar_caso(cliente, c) for c in CASOS]
    bien = sum(1 for r in resultados if r[0])
    return bien == len(CASOS), f"{bien} de {len(CASOS)} casos en la API"


def interfaz_llega_a_api():
    r = httpx2.post(
        INTERFAZ + "/enviar",
        json={"relato": RELATO, "tipo_cliente": "persona"},
        timeout=10,
    )
    datos = r.json()
    ok = r.status_code in (200, 201) and datos.get("estado") == "pendiente_revision_abogado"
    return ok, f"estado {r.status_code}: {datos.get('caso_id')} {datos.get('estado')}"


def baja_limpia():
    compose("down")
    _, restantes = compose("ps", "-q")
    return restantes == "", "no queda ningun contenedor del proyecto"


COMPROBACIONES = [
    ("STK-1", "compose.yaml valido", configuracion_valida),
    ("STK-2", "los servicios arrancan", arranca),
    ("STK-3", "todos los servicios sanos", servicios_sanos),
    ("STK-4", "la API responde", api_responde),
    ("STK-5", "la tabla de casos pasa", casos_pasan),
    ("STK-6", "la interfaz llega a la API", interfaz_llega_a_api),
    ("STK-7", "se apaga sin dejar restos", baja_limpia),
]


def ejecutar():
    cumplidas = 0
    try:
        for i, (id_, descripcion, prueba) in enumerate(COMPROBACIONES):
            try:
                ok, evidencia = prueba()
            except Exception as error:
                ok, evidencia = False, f"error: {error!r}"
            print(f"{'PASA ' if ok else 'FALLA'} {id_} {descripcion} -> {evidencia}")
            cumplidas += 1 if ok else 0
            if i <= 1 and not ok:
                break
    finally:
        compose("down")
    total = len(COMPROBACIONES)
    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")
    return cumplidas == total


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
