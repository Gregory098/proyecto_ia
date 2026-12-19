"""Escribe las tres secciones manuales del registro, SOLO si aun dicen
[COMPLETAR]. Lee los textos, cambialos si algo no es cierto en tu caso.

Uso:  python escribir_manual.py
"""
from pathlib import Path

REGISTRO = Path("docs/registro_ejecucion.md")

TEXTOS = {
    "## Qué se observó": (
        "Los 17 escenarios llegaron por la interfaz y por la API. De partida "
        "se cumplían 14 de 17: los tres fallos (acosa, pensión alimenticia y "
        "sobretiempo) eran de palabras clave exactas y no del código, y se "
        "resolvieron con tres ajustes de configuración medidos en la "
        "bitácora. E-16 era un control y dejó de serlo al usarlo para "
        "ajustar; dos corridas seguidas dieron lo mismo."
    ),
    "## Qué no se probó": (
        "El modelo real de Gemini y la recuperación vectorial con Chroma: el "
        "triage sale de reglas por palabras clave y la orientación de un "
        "corpus ficticio de 6 entradas, así que estos resultados no "
        "demuestran cómo responderá el sistema real. Tampoco se probaron "
        "datos personales reales ni la revisión de un abogado."
    ),
    "## Siguiente paso": (
        "Conectar el triage real (triage_lex.py) y el RAG real a logica.py, "
        "cambiando solo triage y buscar_orientaciones, y volver a ejecutar "
        "los escenarios con controles nuevos que usen palabras no vistas."
    ),
}


def main():
    texto = REGISTRO.read_text(encoding="utf-8")
    for titulo, cuerpo in TEXTOS.items():
        inicio = texto.index(titulo)
        fin = texto.find("\n## ", inicio + 1)
        fin = len(texto) if fin == -1 else fin
        bloque = texto[inicio:fin]
        if "[COMPLETAR]" in bloque:
            texto = texto[:inicio] + f"{titulo}\n{cuerpo}\n" + texto[fin:]
            print(f"escrita: {titulo}")
        else:
            print(f"ya tenia texto, no se toca: {titulo}")
    REGISTRO.write_text(texto, encoding="utf-8")


if __name__ == "__main__":
    main()
