"""Lectura de la configuracion desde variables de entorno.

Regla: nada se lee al importar este modulo. Las variables se leen dentro de
funciones, cuando alguien las pide. Asi el servicio arranca (y /docs y /salud
responden) aunque no exista ninguna clave en el entorno.
"""
import os


class ConfiguracionIncompleta(Exception):
    """Falta una variable de entorno obligatoria."""


def entorno():
    """Dato de configuracion: no es secreto y tiene valor por omision."""
    return os.environ.get("ENTORNO", "desarrollo")


def modelo_configurado():
    """Dice si hay clave, sin revelar cual es."""
    return bool(os.environ.get("GEMINI_API_KEY"))


def clave_modelo():
    """Devuelve la clave solo cuando se necesita, nunca al importar."""
    clave = os.environ.get("GEMINI_API_KEY")
    if not clave:
        raise ConfiguracionIncompleta("Falta la variable de entorno GEMINI_API_KEY.")
    return clave
