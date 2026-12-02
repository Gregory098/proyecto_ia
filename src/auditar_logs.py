"""Gate 2, criterio no compensable 3: revisa los archivos de log del proyecto buscando contenido crudo.

La prueba automática (test_gate2.py) mira los logs que ESTA corrida genera. Este script mira los archivos
que ya existen en disco (logs_rag.jsonl, registros_latencia_costo.jsonl, trazas_agente.jsonl...), porque
un log viejo, escrito por una versión anterior del código, también cuenta si se entrega o se comparte.

Busca dos cosas:
  1. Datos personales con forma reconocible: correos, RUT chileno, teléfonos chilenos y claves de API de Google.
  2. Claves JSON que por su nombre guardan texto crudo (pregunta, entrada, respuesta_final, argumentos...).

Nunca imprime el dato encontrado, solo su tipo y la ubicación (archivo y línea).

Uso:  python src/auditar_logs.py [carpeta]      (termina con código 1 si encuentra algo)
"""
import json
import os
import re
import sys

PATRONES_PII = {
    "correo": re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"),
    "rut": re.compile(r"\b\d{1,2}\.?\d{3}\.?\d{3}-[\dkK]\b"),
    "telefono_cl": re.compile(r"(?<!\d)(?:\+?56[\s-]?)?9[\s-]?\d{4}[\s-]?\d{4}(?!\d)"),
    "clave_api_google": re.compile(r"AIza[0-9A-Za-z_\-]{20,}"),
}
CLAVES_CRUDAS = {"pregunta", "entrada", "respuesta", "respuesta_final", "observacion", "argumentos",
                 "texto", "contenido", "content", "page_content"}
CARPETAS_IGNORADAS = {"venv", ".venv", ".git", "vectorstore", "node_modules", ".pytest_cache", "__pycache__"}
EXTENSIONES = (".jsonl", ".log")


def _claves_crudas(objeto, ruta=""):
    """Claves de texto crudo con un valor no vacío, en cualquier nivel del JSON."""
    if isinstance(objeto, dict):
        for clave, valor in objeto.items():
            if clave in CLAVES_CRUDAS and valor not in ("", None, [], {}):
                yield ruta + clave
            yield from _claves_crudas(valor, ruta + clave + ".")
    elif isinstance(objeto, list):
        for elemento in objeto:
            yield from _claves_crudas(elemento, ruta)


def auditar_archivo(ruta):
    hallazgos = []
    with open(ruta, encoding="utf-8", errors="replace") as f:
        for numero, linea in enumerate(f, start=1):
            if not linea.strip():
                continue
            for tipo, patron in PATRONES_PII.items():
                if patron.search(linea):
                    hallazgos.append({"archivo": ruta, "linea": numero, "tipo": tipo})
            try:
                datos = json.loads(linea)
            except json.JSONDecodeError:
                continue
            for clave in sorted(set(_claves_crudas(datos))):
                hallazgos.append({"archivo": ruta, "linea": numero, "tipo": f"contenido_crudo:{clave}"})
    return hallazgos


def auditar(raiz):
    hallazgos = []
    for carpeta, subcarpetas, archivos in os.walk(raiz):
        subcarpetas[:] = [d for d in subcarpetas if d not in CARPETAS_IGNORADAS]
        for nombre in sorted(archivos):
            if nombre.endswith(EXTENSIONES):
                hallazgos.extend(auditar_archivo(os.path.join(carpeta, nombre)))
    return hallazgos


def main(argv):
    raiz = argv[0] if argv else os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    hallazgos = auditar(raiz)
    revisados = sum(1 for _, _, fs in os.walk(raiz) for n in fs if n.endswith(EXTENSIONES))
    for h in hallazgos:
        print(f"{os.path.relpath(h['archivo'], raiz)}:{h['linea']}  {h['tipo']}")
    if hallazgos:
        print(f"\n{len(hallazgos)} hallazgo(s). Borra ese archivo o regéneralo con el código actual.")
        return 1
    print(f"Sin hallazgos: {revisados} archivo(s) de log revisados, ninguno con datos personales ni texto crudo.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
