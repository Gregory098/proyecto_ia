"""Chequeo gratuito (sin API) de lo básico del flujo RAG: el índice existe y está en .gitignore.
Uso:  python src/preflight.py
"""
import os

from rag_comun import PERSIST_DIR, RAIZ


def preflight_check(persist_directory=PERSIST_DIR, gitignore_path=os.path.join(RAIZ, ".gitignore")):
    problemas = []
    if not os.path.isdir(persist_directory):
        problemas.append(f"{persist_directory} no existe: ¿corriste la indexación?")
    if os.path.exists(gitignore_path):
        with open(gitignore_path, encoding="utf-8") as f:
            lineas = [l.strip().rstrip("/") for l in f]
        if os.path.basename(persist_directory.rstrip("/")) not in lineas:
            problemas.append(f"{os.path.basename(persist_directory)}/ no está en .gitignore")
    else:
        problemas.append("no existe .gitignore en este proyecto")
    return problemas


if __name__ == "__main__":
    problemas = preflight_check()
    if problemas:
        print("Preflight con problemas:")
        for p in problemas:
            print(" -", p)
    else:
        print("Preflight OK: la carpeta del índice existe y está en .gitignore")
