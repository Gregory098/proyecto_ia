"""Busca secretos en el repositorio y en una imagen de Docker (5 comprobaciones).

Uso:
    python buscar_secretos.py                  # revisa archivos y git
    python buscar_secretos.py IMAGEN:ETIQUETA  # ademas revisa la imagen
    python buscar_secretos.py --detalle        # lista cada hallazgo (valor oculto)

Es una red de seguridad, no un sustituto de revisar tus cambios antes de cada
commit: no detecta claves con otro formato o con un nombre sin KEY, TOKEN,
SECRET o PASSWORD.
"""
import re
import subprocess
import sys
from pathlib import Path

CLAVE_GOOGLE = re.compile(r"AIza[0-9A-Za-z_\-]{35}")
NOMBRE_SECRETO = re.compile(r"(KEY|TOKEN|SECRET|PASSWORD)", re.IGNORECASE)
# NOMBRE_EN_MAYUSCULAS = valor sin comillas o con comillas
ASIGNACION = re.compile(
    r"(?<![A-Za-z0-9_])([A-Z][A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)[A-Z0-9_]*)"
    r"\s*[=:]\s*[\"']?([^\s\"'$\{<#,\)\(][^\s\"'#,\)\(]{5,})"
)
ASIGNACION_PY = re.compile(
    r"(?<![A-Za-z0-9_])([A-Z][A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)[A-Z0-9_]*)"
    r"\s*=\s*[\"']([^\s\"'$\{<]{6,})[\"']"
)
# Valores de ejemplo, claramente falsos o vacios de significado.
PLACEHOLDER = re.compile(
    r"^(clave-falsa|clave_falsa|fake|dummy|test|xxx|tu[-_]|your|changeme|ejemplo|example|placeholder|os\.|none|null|true|false)",
    re.IGNORECASE,
)
# Nombres que contienen KEY pero son datos publicos de las imagenes base.
PUBLICOS = {"GPG_KEY"}
IGNORAR_CARPETAS = {".git", "venv", ".venv", ".venv-viejo", "__pycache__", "node_modules",
                    "vectorstore", ".pytest_cache", "kit38"}
IGNORAR_ARCHIVOS = {".env", "requirements-completo.bak", "buscar_secretos.py"}
BINARIOS = {".png", ".jpg", ".jpeg", ".gif", ".pdf", ".odt", ".pptx", ".docx", ".zip", ".pyc", ".sqlite3", ".bin"}


def ocultar(valor):
    return valor[:3] + "***"


def archivos():
    for ruta in sorted(Path(".").rglob("*")):
        if not ruta.is_file():
            continue
        if any(p in IGNORAR_CARPETAS for p in ruta.parts):
            continue
        if ruta.name in IGNORAR_ARCHIVOS or ruta.suffix.lower() in BINARIOS:
            continue
        yield ruta


def hallazgos_en_texto(texto, es_python=False):
    """Devuelve [(numero_de_linea, valor_oculto)] de un texto."""
    resultado = []
    regla = ASIGNACION_PY if es_python else ASIGNACION
    for n, linea in enumerate(texto.splitlines(), start=1):
        for m in CLAVE_GOOGLE.finditer(linea):
            resultado.append((n, ocultar(m.group())))
        for m in regla.finditer(linea):
            nombre, valor = m.group(1), m.group(2)
            if nombre in PUBLICOS or PLACEHOLDER.match(valor):
                continue
            resultado.append((n, f"{nombre} valor {ocultar(valor)}"))
    return resultado


def buscar_en_archivos():
    hallazgos = []
    for ruta in archivos():
        try:
            texto = ruta.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for n, detalle in hallazgos_en_texto(texto, ruta.suffix == ".py"):
            hallazgos.append(f"{ruta}:{n} {detalle}")
    return hallazgos


def git(*args):
    r = subprocess.run(["git", *args], capture_output=True, text=True)
    return r.returncode, r.stdout.strip()


def docker_salida(*args):
    r = subprocess.run(["docker", *args], capture_output=True, text=True)
    return r.returncode, r.stdout.strip()


def archivos_limpios():
    hallazgos = buscar_en_archivos()
    if hallazgos:
        return False, f"{len(hallazgos)} hallazgos: {hallazgos[:3]}"
    return True, "ningun valor con forma de secreto"


def env_ignorado():
    codigo, _ = git("check-ignore", "-q", ".env")
    return codigo == 0, ".env figura en .gitignore"


def env_no_versionado():
    _, listado = git("ls-files", ".env")
    return listado == "", "git no sigue el archivo .env"


def ejemplo_sin_valores():
    ruta = Path(".env.example")
    if not ruta.exists():
        return False, "no existe .env.example"
    con_valor = []
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        if linea.lstrip().startswith("#"):
            continue
        nombre, _, valor = linea.partition("=")
        if NOMBRE_SECRETO.search(nombre) and valor.strip():
            con_valor.append(nombre)
    if con_valor:
        return False, f"secretos con valor: {con_valor}"
    return True, ".env.example existe y no trae secretos"


def secretos_de_imagen(entorno, historial):
    """Cuenta variables con nombre de secreto y valor, en el entorno y el historial."""
    encontrados = []
    for linea in (entorno + "\n" + historial).splitlines():
        for m in ASIGNACION.finditer(linea):
            nombre, valor = m.group(1), m.group(2)
            if nombre not in PUBLICOS and not PLACEHOLDER.match(valor):
                encontrados.append(f"{nombre}={ocultar(valor)}")
    return encontrados


def imagen_limpia():
    imagenes = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not imagenes:
        return True, "sin imagen indicada: no se reviso"
    problemas = []
    for imagen in imagenes:
        codigo, entorno = docker_salida(
            "image", "inspect", "-f", "{{range .Config.Env}}{{println .}}{{end}}", imagen)
        if codigo != 0:
            return False, f"no existe la imagen {imagen}"
        _, historial = docker_salida("history", "--no-trunc", "--format", "{{.CreatedBy}}", imagen)
        encontrados = secretos_de_imagen(entorno, historial)
        if encontrados:
            problemas.append(f"{imagen} guarda {len(encontrados)} valores")
    if problemas:
        return False, "; ".join(problemas)
    return True, f"{', '.join(imagenes)}: sin valores de secretos"


COMPROBACIONES = [
    ("SEC-1", "archivos sin secretos", archivos_limpios),
    ("SEC-2", ".env ignorado por git", env_ignorado),
    ("SEC-3", ".env fuera del repositorio", env_no_versionado),
    ("SEC-4", ".env.example sin secretos", ejemplo_sin_valores),
    ("SEC-5", "imagen sin secretos", imagen_limpia),
]


def ejecutar():
    cumplidas = 0
    for id_, descripcion, prueba in COMPROBACIONES:
        try:
            ok, evidencia = prueba()
        except Exception as error:
            ok, evidencia = False, f"error: {error!r}"
        print(f"{'PASA ' if ok else 'FALLA'} {id_} {descripcion} -> {evidencia}")
        cumplidas += 1 if ok else 0
    if "--detalle" in sys.argv:
        print("\nDetalle de SEC-1:")
        for h in buscar_en_archivos():
            print("  " + h)
    total = len(COMPROBACIONES)
    print(f"\n{cumplidas} de {total} comprobaciones cumplidas")
    return cumplidas == total


if __name__ == "__main__":
    sys.exit(0 if ejecutar() else 1)
