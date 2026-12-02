"""Bloque 32 [Core], Paso 1: el prompt de sistema como ARTEFACTO versionado.

Cada versión guarda: huella (hash del texto exacto), texto, autor, fecha de registro, nota del cambio
y el modelo contra el que se probó. El registro se guarda en registro_prompts.json para que la pregunta
"¿qué prompt exacto produjo esta respuesta?" se pueda contestar buscando la huella (la misma que ya
viaja en los logs de logging_rag.py).

Uso:  python src/registro_prompts.py     (reconstruye y guarda registro_prompts.json)
"""
import difflib
import hashlib
import json
import os
from datetime import date

from dotenv import load_dotenv

from logging_rag import NOMBRE_PROMPT, texto_del_prompt
from rag_comun import PROMPT_TEMPLATE, RAIZ

ARCHIVO_REGISTRO = os.path.join(RAIZ, "registro_prompts.json")  # ruta absoluta: no depende de la carpeta actual
AUTOR = "gregory"


def huella_prompt(texto: str) -> str:
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()[:12]


class RegistroDePrompts:
    def __init__(self):
        self.versiones = []
        self.activas = {}  # nombre -> huella de la versión en producción

    def registrar(self, nombre, texto, autor, nota, modelo=None):
        version = {
            "nombre": nombre, "huella": huella_prompt(texto), "texto": texto,
            "autor": autor, "fecha": str(date.today()), "nota": nota, "modelo": modelo,
        }
        self.versiones.append(version)
        return version

    def ultima(self, nombre):
        candidatas = [v for v in self.versiones if v["nombre"] == nombre]
        return candidatas[-1] if candidatas else None

    def por_huella(self, huella):
        return next((v for v in self.versiones if v["huella"] == huella), None)

    def activar(self, nombre, huella):
        """Marca una versión REGISTRADA como la que está en producción."""
        version = self.por_huella(huella)
        if version is None or version["nombre"] != nombre:
            raise ValueError(f"la huella {huella} no esta registrada para {nombre}")
        self.activas[nombre] = huella

    def guardar(self, ruta=ARCHIVO_REGISTRO):
        with open(ruta, "w", encoding="utf-8") as f:
            json.dump({"versiones": self.versiones, "activas": self.activas}, f,
                      ensure_ascii=False, indent=2)

    @classmethod
    def cargar(cls, ruta=ARCHIVO_REGISTRO):
        if not os.path.exists(ruta):
            raise FileNotFoundError(f"Falta {ruta}. Ejecuta primero: python src/registro_prompts.py")
        with open(ruta, encoding="utf-8") as f:
            datos = json.load(f)
        registro = cls()
        registro.versiones = datos["versiones"]
        registro.activas = datos.get("activas", {})
        return registro


def diff_prompts(anterior: str, nueva: str) -> list[str]:
    """Qué palabras se agregaron (+) o quitaron (-) entre dos versiones (el mismo mecanismo de git diff)."""
    return list(difflib.unified_diff(
        anterior.split(), nueva.split(), fromfile="version_anterior", tofile="version_nueva", lineterm="",
    ))


def construir_registro(modelo=None) -> RegistroDePrompts:
    """Las dos versiones REALES del prompt del proyecto, tomadas del propio código (no copiadas a mano)."""
    load_dotenv()  # para leer GEMINI_MODEL del .env: el registro debe anotar el modelo REAL en uso
    modelo = modelo or os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    registro = RegistroDePrompts()
    registro.registrar(NOMBRE_PROMPT, PROMPT_TEMPLATE, AUTOR,
                       "version original (Bloque 26): un solo texto con contexto y pregunta", modelo)
    registro.registrar(NOMBRE_PROMPT, texto_del_prompt(), AUTOR,
                       "separa roles system/human, delimita el contexto con <contexto> y agrega "
                       "instruccion anti-inyeccion (Bloque 31)", modelo)
    registro.activar(NOMBRE_PROMPT, registro.ultima(NOMBRE_PROMPT)["huella"])
    return registro


if __name__ == "__main__":
    registro = construir_registro()
    for v in registro.versiones:
        print(v["huella"], "-", v["nota"])
    v1, v2 = registro.versiones
    print("huellas distintas?", v1["huella"] != v2["huella"])
    print("ultima:", registro.ultima(NOMBRE_PROMPT)["huella"])
    print("\nDiff entre las dos versiones (+ agregado, - quitado):")
    for linea in diff_prompts(v1["texto"], v2["texto"]):
        print(linea)
    registro.guardar()
    print(f"\nGuardado en {ARCHIVO_REGISTRO}")
