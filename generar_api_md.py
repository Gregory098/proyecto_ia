"""Genera docs/api.md ejecutando cada ejemplo contra la aplicacion.

Uso:
    python generar_api_md.py              # escribe docs/api.md
    python generar_api_md.py --comprobar  # falla si no esta al dia
Se ejecuta desde la raiz del repositorio. Usa la aplicacion en memoria con
un registro de casos temporal, asi que el resultado es siempre el mismo.
"""
import contextlib
import json
import os
import re
import sys
import tempfile
from pathlib import Path

from fastapi.testclient import TestClient

from ejemplos_api import EJEMPLOS, SALUD_CAMPOS, VALORES_CASO
from servicio.main import app

SALIDA = Path("docs/api.md")
BASE = "http://127.0.0.1:8000"
CORRECTA = "Respuesta correcta."
FECHA = re.compile(r'"fecha": "[^"]+"')
ENTORNO_BASE = {"GEMINI_API_KEY": None, "ENTORNO": None}


@contextlib.contextmanager
def con_entorno(entorno):
    """Fija variables de entorno y las restaura al salir."""
    antes = {n: os.environ.get(n) for n in entorno}
    for nombre, valor in entorno.items():
        if valor is None:
            os.environ.pop(nombre, None)
        else:
            os.environ[nombre] = valor
    try:
        yield
    finally:
        for nombre, valor in antes.items():
            if valor is None:
                os.environ.pop(nombre, None)
            else:
                os.environ[nombre] = valor


def regla(esquema):
    """Resume las restricciones de un campo en una frase corta."""
    partes = []
    if "minLength" in esquema and "maxLength" in esquema:
        partes.append(f"{esquema['minLength']} a {esquema['maxLength']} caracteres")
    if "pattern" in esquema:
        partes.append(f"formato `{esquema['pattern']}`")
    if "enum" in esquema:
        partes.append("uno de: " + ", ".join(esquema["enum"]))
    return ", ".join(partes) or "sin restriccion"


def esquema_de(spec, ref):
    return spec["components"]["schemas"][ref.rsplit("/", 1)[1]]


def curl(ej):
    orden = f"curl -s {BASE}{ej['ruta']}"
    if "json" in ej:
        cuerpo = json.dumps(ej["json"], ensure_ascii=False)
        orden = (
            f"curl -s -X {ej['metodo']} {BASE}{ej['ruta']} \\\n"
            '  -H "Content-Type: application/json" \\\n'
            f"  -d '{cuerpo}'"
        )
    return orden


def python_de(ej):
    """El mismo ejemplo como una linea de Python (sirve en PowerShell)."""
    url = f"{BASE}{ej['ruta']}"
    if "json" in ej:
        llamada = f"httpx2.post('{url}', json={ej['json']!r})"
    else:
        llamada = f"httpx2.get('{url}')"
    return (
        'python -c "import httpx2; '
        f'r = {llamada}; print(r.status_code, r.json())"'
    )


def ejecutar(cliente, ej):
    r = cliente.request(ej["metodo"], ej["ruta"], json=ej.get("json"))
    return r.status_code, r.json()


def ruta_de(ejemplo_ruta):
    """/casos/CASO-0001 se documenta bajo /casos/{caso_id}."""
    if ejemplo_ruta.startswith("/casos/"):
        return "/casos/{caso_id}"
    return ejemplo_ruta


def seccion_ejemplo(cliente, ej):
    estado, cuerpo = ejecutar(cliente, ej)
    texto = json.dumps(cuerpo, ensure_ascii=False, indent=2)
    texto = FECHA.sub('"fecha": "<fecha y hora UTC del registro>"', texto)
    return [
        f"#### {ej['id']}. {ej['titulo']}",
        "",
        "```",
        curl(ej),
        "```",
        "",
        "En Windows PowerShell, o si prefieres Python:",
        "",
        "```",
        python_de(ej),
        "```",
        "",
        f"Respuesta: estado **{estado}**.",
        "",
        "```json",
        texto,
        "```",
        "",
    ]


def datos_extra(metodo, ruta):
    """Tablas que el contrato no tiene y quien usa la API necesita."""
    if ruta == "/salud":
        lineas = ["**Campos de la respuesta**", "",
                  "| Campo | Significado |", "|-------|-------------|"]
        lineas += [f"| `{n}` | {t} |" for n, t in SALUD_CAMPOS.items()]
        return lineas + [""]
    if ruta == "/casos" and metodo == "post":
        lineas = ["**Valores de la respuesta**", "",
                  "| Campo | Valores |", "|-------|---------|"]
        lineas += [f"| `{n}` | {t} |" for n, t in VALORES_CASO.items()]
        lineas += ["", "**Notas**", "",
                   "- El identificador es correlativo (CASO-0001, CASO-0002...) "
                   "y el formato admite hasta CASO-9999. Pasado ese numero el "
                   "siguiente seria CASO-10000, que la consulta rechaza por "
                   "tener cinco digitos; el proyecto trabaja con datos "
                   "ficticios y no lo ha ampliado.",
                   "- El servicio no limita la tasa de peticiones; el registro "
                   "de casos usa un candado para no repetir identificadores.",
                   "- El 503 esta reservado para cuando el modelo real no "
                   "responde. Con el motor simulado actual no se produce; si "
                   "aparece, el cliente puede reintentar pasados unos minutos. "
                   "El 502 lo da la interfaz web cuando no alcanza a la API.",
                   "- El 503 de la API usa la misma forma de error que el 422 "
                   "(codigo y mensaje); su codigo es servicio_no_disponible.",
                   "- CASO-0000 solo muestra la forma del formato: no existe "
                   "ese identificador y el primer caso es CASO-0001.",
                   "- En el motor simulado la urgencia sale de la materia "
                   "detectada por palabras clave: alta para ley_karin y "
                   "penal, media para laboral, familia, tributario y civil, "
                   "y baja si no reconoce ninguna.",
                   "- tipo_cliente distingue mayusculas: solo persona o "
                   "empresa, en minusculas; cualquier otro valor da 422.", ""]
        return lineas
    if ruta.startswith("/casos/") and metodo == "get":
        return ["**Valores de la respuesta**", "",
                "| Campo | Valores |", "|-------|---------|",
                "| `fecha` | Fecha y hora UTC del registro, en formato ISO 8601 "
                "con segundos, por ejemplo 2026-12-19T17:00:00+00:00. |",
                "| (resto) | Solo metadatos: no trae el relato ni el resumen, "
                "porque el registro no los guarda. |", ""]
    return []


def seccion_operacion(cliente, spec, metodo, ruta, op):
    lineas = [f"## {metodo.upper()} {ruta}", "", op["summary"] + ".", ""]
    if op.get("description"):
        lineas += [op["description"], ""]
    for p in op.get("parameters", []):
        lineas += [
            "**Parametro de ruta**", "",
            "| Nombre | Regla | Descripcion |",
            "|--------|-------|-------------|",
            f"| `{p['name']}` | {regla(p['schema'])} | {p.get('description', '')} |",
            "",
        ]
    if "requestBody" in op:
        ref = op["requestBody"]["content"]["application/json"]
        campos = esquema_de(spec, ref["schema"]["$ref"])["properties"]
        obligatorios = esquema_de(spec, ref["schema"]["$ref"]).get("required", [])
        lineas += ["**Cuerpo (JSON)**", "",
                   "| Campo | Obligatorio | Regla | Descripcion |",
                   "|-------|-------------|-------|-------------|"]
        for nombre, e in campos.items():
            si = "Si" if nombre in obligatorios else "No"
            lineas.append(
                f"| `{nombre}` | {si} | {regla(e)} | {e.get('description', '')} |"
            )
        lineas += ["", "Los campos que no estan en esta tabla se ignoran.", ""]
    lineas += ["**Respuestas**", "", "| Estado | Significado |",
               "|--------|-------------|"]
    for codigo, r in op["responses"].items():
        texto = CORRECTA if codigo == "200" else r.get("description", "")
        lineas.append(f"| {codigo} | {texto} |")
    lineas.append("")
    lineas += datos_extra(metodo, ruta)
    lineas += ["**Ejemplos**", ""]
    for ej in EJEMPLOS:
        es_esta = ej["metodo"] == metodo.upper()
        if es_esta and ruta_de(ej["ruta"]) == ruta:
            with con_entorno({**ENTORNO_BASE, **ej.get("entorno", {})}):
                lineas += seccion_ejemplo(cliente, ej)
    return lineas


def seccion_errores(spec):
    campos = esquema_de(spec, "#/components/schemas/ErrorRespuesta")
    lineas = ["## Formato de los errores", "",
              "Todos los errores tienen la misma forma y nunca repiten lo "
              "que envio el cliente:", "",
              "| Campo | Descripcion |", "|-------|-------------|"]
    for nombre, e in campos["properties"].items():
        lineas.append(f"| `{nombre}` | {e.get('description', '')} |")
    return lineas + [""]


def sin_ejemplos(spec):
    """Operaciones del servicio que ningun ejemplo ilustra."""
    cubiertas = {(ej["metodo"], ruta_de(ej["ruta"])) for ej in EJEMPLOS}
    return [
        f"{metodo.upper()} {ruta}"
        for ruta, metodos in spec["paths"].items()
        for metodo in metodos
        if (metodo.upper(), ruta) not in cubiertas
    ]


def documento():
    spec = app.openapi()
    lineas = [
        "# Referencia de la API",
        "",
        "Generado por `generar_api_md.py`: cada respuesta es la que el "
        "servicio devuelve. No se edita a mano.",
        "",
        f"Direccion base: {BASE}",
        "",
    ]
    registro = Path(tempfile.mkdtemp()) / "registro_casos.jsonl"
    with con_entorno({"REGISTRO_CASOS": str(registro)}):
        cliente = TestClient(app, raise_server_exceptions=False)
        for ruta, metodos in spec["paths"].items():
            for metodo, op in metodos.items():
                lineas += seccion_operacion(cliente, spec, metodo, ruta, op)
    lineas += seccion_errores(spec)
    return "\n".join(lineas)


def main(argumentos):
    faltan = sin_ejemplos(app.openapi())
    if faltan:
        print("sin ejemplos: " + ", ".join(faltan))
        return 1
    texto = documento()
    if "--comprobar" in argumentos:
        actual = SALIDA.read_text(encoding="utf-8")
        if actual != texto:
            print(f"{SALIDA} esta desactualizado: "
                  "ejecuta python generar_api_md.py")
            return 1
        print(f"{SALIDA} esta al dia con el servicio")
        return 0
    SALIDA.parent.mkdir(exist_ok=True)
    SALIDA.write_text(texto, encoding="utf-8")
    print(f"escrito {SALIDA}: {len(EJEMPLOS)} ejemplos ejecutados")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
