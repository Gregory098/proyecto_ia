"""Pipeline de texto (Bloque 15): limpiar -> tokenizar -> (opcional) vectorizar.

Idea central: antes de MEDIR texto hay que dejarlo en un formato comparable.
Si no, la métrica castiga diferencias de formato ("Hola," vs "hola") que no
tienen nada que ver con el contenido.
"""
import re
from collections import Counter


def limpiar_texto(texto: str) -> str:
    """Normaliza el texto: minúsculas, sin puntuación, sin espacios repetidos."""
    if not isinstance(texto, str):
        tipo = type(texto).__name__
        raise TypeError(f"limpiar_texto espera str, no {tipo}")
    texto = texto.lower()
    # [^\w\s] = "todo lo que NO sea letra/número/espacio" -> se borra.
    # En Python 3, \w incluye tildes y la ñ, así que el español se conserva.
    texto = re.sub(r"[^\w\s]", "", texto)
    # \s+ = "uno o más espacios/saltos de línea" -> un solo espacio.
    texto = re.sub(r"\s+", " ", texto).strip()
    return texto


def tokenizar(texto_limpio: str) -> list[str]:
    """Parte un texto ya limpio en palabras (tokens), separando por espacios."""
    return texto_limpio.split()


def procesar_texto(texto: str) -> list[str]:
    """Limpieza + tokenización en un solo paso (para no olvidar ninguno)."""
    return tokenizar(limpiar_texto(texto))


def vectorizar(tokens: list[str]) -> Counter:
    """Bolsa de palabras: cuenta cuántas veces aparece cada token."""
    return Counter(tokens)


if __name__ == "__main__":
    texto = "El gato, el perro y el gato corren."
    limpio = limpiar_texto(texto)
    tokens = tokenizar(limpio)
    print("Texto limpio:", limpio)
    print("Tokens:", tokens)
    print("Conteo:", vectorizar(tokens))
