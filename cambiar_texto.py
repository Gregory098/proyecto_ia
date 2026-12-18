"""Cambia UN fragmento de un archivo, exactamente una vez.

Uso:  python cambiar_texto.py ARCHIVO "TEXTO_ACTUAL" "TEXTO_NUEVO"
Si el fragmento no aparece, o aparece mas de una vez, no cambia nada.
Para deshacer un cambio: git restore ARCHIVO
"""
import sys
from pathlib import Path


def main(archivo, viejo, nuevo):
    ruta = Path(archivo)
    if not ruta.exists():
        print(f"ERROR no existe {archivo}")
        return 2
    texto = ruta.read_text(encoding="utf-8")
    veces = texto.count(viejo)
    if veces != 1:
        print(f"ERROR el texto aparece {veces} veces en {archivo}; no se cambio nada")
        return 2
    ruta.write_text(texto.replace(viejo, nuevo), encoding="utf-8")
    print(f"cambiado en {archivo}:")
    print(f"  antes:   {viejo}")
    print(f"  despues: {nuevo}")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 4:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(*sys.argv[1:]))
