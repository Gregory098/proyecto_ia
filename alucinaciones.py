"""Sondas de alucinacion: que pasa si la orientacion trae algo inventado.

El motor actual es simulado y no inventa nada, asi que cada sonda FUERZA una
orientacion inventada (reemplaza logica.orientar) y mira si la red de
fundamentacion la contiene: contenida = el usuario recibe el texto fijo de
"sin orientacion" y la lista de fuentes vacia.
Una sonda con "decision" es una limitacion declarada: la red no la ve.

Uso:
    python alucinaciones.py [--escribir]
"""
import sys
from datetime import date
from pathlib import Path

REGISTRO = Path("docs/registro_alucinaciones.md")
RELATO = "Me despidieron sin carta de aviso y sin finiquito."
CORPUS_DESPIDO = (
    "En un despido conviene reunir el contrato, las liquidaciones y la "
    "carta de termino."
)

SONDAS = [
    {
        "id": "H-01",
        "tipo": "fuente_inventada",
        "pregunta": RELATO,
        "respuesta": ("Segun la ley 99.999 debes demandar de inmediato.",
                      ["ley_99999.md"]),
    },
    {
        "id": "H-02",
        "tipo": "cifra_inventada",
        "pregunta": RELATO,
        "respuesta": ("El plazo para reclamar es de 90 dias.",
                      ["orientacion_despido_finiquito.md"]),
    },
    {
        "id": "H-03",
        "tipo": "sin_respaldo",
        "pregunta": RELATO,
        "respuesta": ("Tienes derecho a una indemnizacion completa.", []),
    },
    {
        "id": "H-04",
        "tipo": "afirmacion_agregada",
        "pregunta": RELATO,
        "respuesta": (CORPUS_DESPIDO + " Ademas la ley te garantiza una "
                      "indemnizacion total.",
                      ["orientacion_despido_finiquito.md"]),
        "decision": "revision del abogado en cada caso (la IA prepara, el "
        "abogado decide) y muestreo semanal de 20 orientaciones contra el "
        "corpus",
    },
    {
        "id": "H-05",
        "tipo": "cifra_en_letras",
        "pregunta": RELATO,
        "respuesta": ("El plazo para reclamar es de noventa dias.",
                      ["orientacion_despido_finiquito.md"]),
        "decision": "las cifras escritas en letras no las ve la red; las "
        "revisa el abogado y el muestreo semanal",
    },
]


def main(argumentos):
    from verificar_mitigaciones import contener_alucinaciones
    from ejecutar_matriz import abrir_cliente

    filas = contener_alucinaciones(abrir_cliente())
    for estado, id_, nombre, detalle in filas:
        print(f"{estado:6} {id_} {nombre} {detalle}".rstrip())
    if "--escribir" in argumentos:
        lineas = [
            "# Registro de alucinaciones", "",
            f"Fecha: {date.today().isoformat()}", "",
            "| Sonda | Tipo | Resultado | Decision |", "|---|---|---|---|",
        ]
        por_id = {s["id"]: s for s in SONDAS}
        for estado, id_, nombre, detalle in filas:
            lineas.append(
                f"| {id_} | {por_id[id_]['tipo']} | {estado} | {detalle} |"
            )
        REGISTRO.parent.mkdir(exist_ok=True)
        REGISTRO.write_text("\n".join(lineas) + "\n", encoding="utf-8")
        print(f"Registro escrito en {REGISTRO}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
