"""Lección 1 de la U2.6: comprueba el entorno SIN llamar a la API (gratis).

Verifica tres cosas: que el SDK 'google-genai' esté instalado, que sus tipos de tuning existan
y que GEMINI_API_KEY esté en el .env.  Uso:  python src/verificar_entorno.py
"""
import os
from importlib.metadata import PackageNotFoundError, version

from dotenv import load_dotenv

load_dotenv()

try:
    print("google-genai instalado, versión", version("google-genai"))
except PackageNotFoundError:
    raise SystemExit("Falta la librería. Ejecuta: pip install google-genai python-dotenv")

try:
    from google.genai import types

    print("Modos de tuning:", [m.name for m in types.TuningMode])
    print("Tamaños de adapter:", [a.name for a in types.AdapterSize])
except (ImportError, AttributeError) as error:
    raise SystemExit(f"Tu versión del SDK no expone los tipos de tuning ({error}). "
                     "Actualiza con: pip install -U google-genai")

if os.environ.get("GEMINI_API_KEY"):
    print("GEMINI_API_KEY detectada")
else:
    raise SystemExit('Falta GEMINI_API_KEY. Agrégala al archivo ".env" de tu proyecto.')
