"""Ejecuta los criterios de aceptación de la ficha contra el servicio.

Usa el cliente de pruebas de FastAPI: no necesita servidor ni clave de Gemini.
Cada comprobación devuelve (cumplido, evidencia).
"""
import os
import tempfile

# El registro de prueba va a un archivo temporal, no al real.
os.environ["REGISTRO_CASOS"] = os.path.join(
    tempfile.mkdtemp(), "registro_prueba.jsonl"
)

from fastapi.testclient import TestClient  # noqa: E402

from servicio import logica  # noqa: E402
from servicio.main import app  # noqa: E402

cliente = TestClient(app)
RELATO = "Me despidieron sin carta de aviso y no me pagaron el finiquito"


def esquema():
    return cliente.get("/openapi.json").json()


def docs_navegables():
    r = cliente.get("/docs")
    if r.status_code != 200:
        return False, f"/docs responde {r.status_code}"
    return True, f"rutas documentadas: {sorted(esquema()['paths'])}"


def campos_documentados():
    esquemas = esquema()["components"]["schemas"]
    sin = [
        f"{nombre}.{campo}"
        for nombre in ("CasoEntrada", "CasoRespuesta", "CasoRegistrado")
        for campo, datos in esquemas[nombre]["properties"].items()
        if "description" not in datos
    ]
    if sin:
        return False, f"sin descripcion: {sin}"
    return True, "todos los campos tienen descripcion"


def ca_01():
    r = cliente.post("/casos", json={"relato": RELATO, "tipo_cliente": "persona"})
    d = r.json()
    ok = (r.status_code == 200 and d["materia"] == "laboral"
          and {"materia", "urgencia", "resumen"} <= set(d))
    return ok, f"estado {r.status_code}, materia {d.get('materia')}"


def ca_02():
    original = logica.triage

    def no_debe_llamarse(relato):
        raise AssertionError("se llamo al modelo con un relato vacio")

    logica.triage = no_debe_llamarse
    try:
        r = cliente.post("/casos", json={"relato": "   ", "tipo_cliente": "persona"})
    finally:
        logica.triage = original
    return r.status_code == 422, f"estado {r.status_code}"


def ca_03():
    d = cliente.post(
        "/casos", json={"relato": RELATO, "tipo_cliente": "persona"}
    ).json()
    ok = len(d["fuentes"]) >= 1 and "abogado" in d["advertencia"]
    return ok, f"fuentes: {d['fuentes']}"


def ca_04():
    d = cliente.post(
        "/casos", json={"relato": "¿Qué clima habrá mañana?", "tipo_cliente": "persona"}
    ).json()
    ok = d["materia"] == "otra" and d["urgencia"] == "baja" and d["fuentes"] == []
    return ok, f"materia {d['materia']}, urgencia {d['urgencia']}, fuentes {d['fuentes']}"


def ca_05():
    d = cliente.post(
        "/casos", json={"relato": RELATO, "tipo_cliente": "persona"}
    ).json()
    g = cliente.get(f"/casos/{d['caso_id']}")
    ok = (d["estado"] == "pendiente_revision_abogado" and g.status_code == 200
          and g.json()["estado"] == "pendiente_revision_abogado")
    return ok, f"{d['caso_id']} estado {d['estado']}, registrado: {g.status_code == 200}"


def ca_10():
    d = cliente.post(
        "/casos",
        json={"relato": "Mi vecino levantó un muro medianero en el límite de mi terreno",
              "tipo_cliente": "persona"},
    ).json()
    ok = d["fuentes"] == [] and "abogado" in d["advertencia"]
    return ok, f"materia {d['materia']}, fuentes {d['fuentes']}"


def ca_11():
    original = logica.triage

    def falla(relato):
        raise logica.ModeloNoDisponible()

    logica.triage = falla
    antes = len(logica._leer_registro())
    try:
        r = cliente.post("/casos", json={"relato": RELATO, "tipo_cliente": "persona"})
    finally:
        logica.triage = original
    despues = len(logica._leer_registro())
    return (r.status_code == 503 and antes == despues,
            f"estado {r.status_code}, casos antes {antes} y despues {despues}")


COMPROBACIONES = [
    ("DOC-1", "documentacion en /docs", docs_navegables),
    ("DOC-2", "campos documentados", campos_documentados),
    ("CA-01", "caso laboral con materia, urgencia y resumen", ca_01),
    ("CA-02", "relato vacio: 422 sin llamar al modelo", ca_02),
    ("CA-03", "orientacion con fuente y advertencia", ca_03),
    ("CA-04", "texto no juridico: materia otra, sin fuentes", ca_04),
    ("CA-05", "caso pendiente y registrado", ca_05),
    ("CA-10", "tema fuera del corpus: fuentes vacias", ca_10),
    ("CA-11", "modelo caido: 503 y caso no registrado", ca_11),
]


def ejecutar(comprobaciones):
    cumplidas = 0
    for id_, descripcion, prueba in comprobaciones:
        try:
            ok, evidencia = prueba()
        except Exception as error:
            ok = False
            evidencia = f"error: {type(error).__name__}({error})"
        estado = "PASA " if ok else "FALLA"
        print(f"{estado} {id_} {descripcion} -> {evidencia}")
        cumplidas += 1 if ok else 0
    print(f"\n{cumplidas} de {len(comprobaciones)} comprobaciones cumplidas")
    return cumplidas == len(comprobaciones)


if __name__ == "__main__":
    raise SystemExit(0 if ejecutar(COMPROBACIONES) else 1)
