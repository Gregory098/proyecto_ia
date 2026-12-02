"""Gate 2: revisa el entorno ANTES de la corrida final (el equivalente a verificar_entorno.py de la guía).

Comprueba: versión de Python, paquetes instalados y declarados en requirements.txt, GEMINI_API_KEY definida
(nunca la imprime), que .env y vectorstore/ estén ignorados por Git, y que el índice persistido exista y
no esté vacío. Termina con código 1 si algo falta y dice qué corregir.

(Se llama verificar_gate2.py porque verificar_entorno.py ya existe en este proyecto, de la Unidad 2.6.)

Uso:  python src/verificar_gate2.py
"""
import os
import subprocess
import sys
from importlib.metadata import PackageNotFoundError, version

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PAQUETES = ["langchain-core", "langchain-chroma", "langchain-google-genai", "langchain-text-splitters",
            "langgraph", "chromadb", "python-dotenv", "pytest"]


def _ignorado_por_git(raiz, ruta):
    """True/False según `git check-ignore`; None si no se puede saber (no es un repositorio o falta git)."""
    try:
        codigo = subprocess.run(["git", "-C", raiz, "check-ignore", "-q", ruta], capture_output=True).returncode
    except FileNotFoundError:
        return None
    return {0: True, 1: False}.get(codigo)


def verificar(raiz=RAIZ, variables=None, indice=None):
    """Devuelve (lineas_informe, problemas). `variables` e `indice` se pueden inyectar para probar."""
    variables = os.environ if variables is None else variables
    indice = indice or os.path.join(raiz, "vectorstore")
    informe, problemas = [], []

    informe.append(f"Python: {sys.version.split()[0]}")
    if sys.version_info < (3, 10):
        problemas.append("usar Python 3.10 o superior")

    requisitos = ""
    ruta_req = os.path.join(raiz, "requirements.txt")
    if os.path.exists(ruta_req):
        with open(ruta_req, encoding="utf-8") as f:
            requisitos = f.read().lower().replace("_", "-")
    else:
        problemas.append("falta requirements.txt (genéralo con: pip freeze > requirements.txt)")
    for paquete in PAQUETES:
        try:
            informe.append(f"{paquete}: {version(paquete)}")
        except PackageNotFoundError:
            informe.append(f"{paquete}: NO instalado")
            problemas.append(f"instalar {paquete}")
            continue
        if requisitos and paquete.lower() not in requisitos:
            problemas.append(f"{paquete} está instalado pero no figura en requirements.txt")

    estado = "definida" if variables.get("GEMINI_API_KEY") else "FALTA"
    informe.append(f"GEMINI_API_KEY: {estado}")
    if estado == "FALTA":
        problemas.append("definir GEMINI_API_KEY en el archivo .env")

    for ruta in (".env", "vectorstore/"):  # la barra final: un patron "vectorstore/" solo se aplica a carpetas
        ignorado = _ignorado_por_git(raiz, ruta)
        informe.append(f"git ignora {ruta}: " + {True: "sí", False: "NO", None: "no se pudo comprobar"}[ignorado])
        if ignorado is False:
            problemas.append(f"agregar {ruta.rstrip('/')} a .gitignore")

    if os.path.isdir(indice) and os.listdir(indice):
        informe.append(f"índice en {os.path.relpath(indice, raiz)}/: ok")
    else:
        informe.append(f"índice en {os.path.relpath(indice, raiz)}/: NO existe o está vacío")
        problemas.append("indexar el corpus: python src/indexar_corpus.py")
    return informe, problemas


if __name__ == "__main__":
    try:
        from dotenv import load_dotenv
        load_dotenv(os.path.join(RAIZ, ".env"))
    except ImportError:
        pass
    lineas, problemas = verificar()
    print("\n".join(lineas))
    print()
    if problemas:
        print("Pendiente: " + "; ".join(problemas))
        sys.exit(1)
    print("Entorno listo para la corrida final")
