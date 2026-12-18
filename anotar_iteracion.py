"""Agrega una fila a docs/bitacora_ajustes.md MIDIENDO la cifra 'Despues'.

Uso (con la composicion levantada y reconstruida con el cambio):
    python anotar_iteracion.py N "Que fallo" "Palanca" "Cambio" "ANTES" DECISION
Ejemplo:
    python anotar_iteracion.py 1 "E-07: ..." "configuracion (palabras clave)" \
        "agregar acosa" "14 de 17" conservar
ANTES es la cifra que viste ANTES del cambio ("14 de 17"). La cifra
'Despues' no se escribe a mano: este script ejecuta los escenarios.
"""
import sys
from pathlib import Path

import ejecutar_escenarios as ee

BITACORA = Path("docs/bitacora_ajustes.md")
ENCABEZADO = (
    "# Bitácora de ajustes\n\n"
    "| Iteración | Qué falló | Palanca | Cambio | Antes | Después | Decisión |\n"
    "|---|---|---|---|---|---|---|\n"
)


def main(n, fallo, palanca, cambio, antes, decision):
    if decision not in ("conservar", "descartar"):
        print("ERROR la decision es 'conservar' o 'descartar'")
        return 2
    resultados = ee.correr()
    cumplidos = sum(1 for r in resultados if not r["motivos"])
    despues = f"{cumplidos} de {len(resultados)}"
    BITACORA.parent.mkdir(exist_ok=True)
    if not BITACORA.exists():
        BITACORA.write_text(ENCABEZADO, encoding="utf-8")
    fila = f"| {n} | {fallo} | {palanca} | {cambio} | {antes} | {despues} | {decision} |\n"
    with BITACORA.open("a", encoding="utf-8") as archivo:
        archivo.write(fila)
    print(f"fila {n} anotada: {antes} -> {despues} ({decision})")
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 7:
        print(__doc__)
        sys.exit(2)
    sys.exit(main(*sys.argv[1:]))
