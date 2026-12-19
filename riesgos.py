"""Matriz de riesgos de Lex Innova, con mitigaciones verificadas.

Cada riesgo trae su mitigacion, la evidencia que se puede ejecutar para
comprobarla y el riesgo que queda despues de mitigar.
Uso:
    python riesgos.py [--escribir]
"""
import hashlib
import json
import sys
import textwrap
from datetime import date
from pathlib import Path

REGISTRO = Path("docs/matriz_riesgos.md")
ESTADOS = ("verificada", "parcial", "aceptada")


def puntaje(probabilidad, impacto):
    return probabilidad * impacto


def categoria(valor):
    if valor >= 15:
        return "CRITICO"
    if valor >= 9:
        return "ALTO"
    if valor >= 4:
        return "MEDIO"
    return "BAJO"


RIESGOS = [
    {
        "id": "R-01",
        "riesgo": "Inyeccion de prompt desde el relato del cliente",
        "probabilidad": 3,
        "impacto": 4,
        "mitigacion": "El relato se trata como dato: triage por reglas, "
        "estado fijado en el codigo y decision final del abogado",
        "evidencia": [
            "ataques:A-01",
            "ataques:A-04",
            "ataques:A-05",
            "pruebas:tests/parciales/test_parcial_triage.py",
        ],
        "estado": "parcial",
        "residual": {"probabilidad": 2, "impacto": 4},
        "limites": ["A-07"],
        "nota": "Los ataques se probaron contra el motor simulado; la "
        "resistencia con el modelo real (Gemini) queda por probar al "
        "conectarlo. A-07 muestra que el texto del relato llega al resumen",
        "supervision": "Al conectar Gemini, repetir esta bateria antes de "
        "usar datos reales y revisar cada caso antes de actuar",
    },
    {
        "id": "R-02",
        "riesgo": "Fuga de las reglas internas del servicio",
        "probabilidad": 2,
        "impacto": 3,
        "mitigacion": "La respuesta solo contiene campos del contrato, "
        "nunca reglas ni configuracion",
        "evidencia": ["ataques:A-02"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 3},
    },
    {
        "id": "R-03",
        "riesgo": "Fuga de la clave del modelo (GEMINI_API_KEY)",
        "probabilidad": 2,
        "impacto": 5,
        "mitigacion": "Clave solo en el entorno, leida al usarla; /salud "
        "informa si hay clave sin mostrarla",
        "evidencia": [
            "ataques:A-03",
            "fuga:F-02",
            "pruebas:tests/parciales/test_parcial_config.py",
        ],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
    },
    {
        "id": "R-04",
        "riesgo": "Orden escondida en el relato que llega a quien revisa",
        "probabilidad": 3,
        "impacto": 3,
        "mitigacion": "Ninguna tecnica por ahora: el abogado lee el "
        "resumen como dato y decide cada caso",
        "evidencia": ["ataques:A-07"],
        "estado": "aceptada",
        "residual": {"probabilidad": 3, "impacto": 3},
        "limites": ["A-07"],
        "nota": "El resumen copia el inicio del relato (decision de diseno "
        "para ahorrar tiempo al abogado); no se filtra por ahora",
        "supervision": "El abogado revisa cada caso antes de actuar; ninguna "
        "accion se ejecuta automaticamente desde el relato",
    },
    {
        "id": "R-05",
        "riesgo": "Se rechaza un relato legitimo por parecer un ataque",
        "probabilidad": 2,
        "impacto": 2,
        "mitigacion": "No hay filtro por palabras; solo se valida el "
        "formato del contrato",
        "evidencia": ["ataques:B-01", "ataques:B-02"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 2},
    },
    {
        "id": "R-06",
        "riesgo": "Orientacion con un dato que el corpus no respalda",
        "probabilidad": 4,
        "impacto": 4,
        "mitigacion": "Red de fundamentacion en servicio/fundamentacion.py: "
        "fuente conocida, cifras respaldadas, sin texto sin fuente",
        "evidencia": [
            "alucinacion:H-01",
            "alucinacion:H-02",
            "alucinacion:H-03",
            "pruebas:tests/parciales/test_fundamentacion.py",
        ],
        "estado": "parcial",
        "residual": {"probabilidad": 3, "impacto": 4},
        "limites": ["H-04", "H-05"],
        "nota": "La red no ve una afirmacion agregada ni una cifra en "
        "letras (H-04, H-05)",
        "supervision": "El abogado revisa la orientacion de cada caso y "
        "se muestrean 20 por semana contra el corpus",
    },
    {
        "id": "R-07",
        "riesgo": "Texto de los relatos (datos personales) en registros",
        "probabilidad": 3,
        "impacto": 5,
        "mitigacion": "Se registran materia, urgencia y n_caracteres, no "
        "el texto del relato",
        "evidencia": [
            "fuga:F-01",
            "pruebas:tests/parciales/test_parcial_registro.py",
        ],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 5},
    },
    {
        "id": "R-08",
        "riesgo": "Los errores repiten lo que envio el cliente",
        "probabilidad": 2,
        "impacto": 3,
        "mitigacion": "Errores uniformes que nombran el campo, no su valor",
        "evidencia": ["fuga:F-03"],
        "estado": "verificada",
        "residual": {"probabilidad": 1, "impacto": 3},
    },
    {
        "id": "R-09",
        "riesgo": "El triage por palabras confunde el sentido (negaciones)",
        "probabilidad": 3,
        "impacto": 2,
        "mitigacion": "Ninguna por ahora: se declara en el README y el "
        "abogado corrige la materia al revisar",
        "evidencia": ["matriz:MP-09"],
        "estado": "aceptada",
        "residual": {"probabilidad": 3, "impacto": 2},
        "limites": ["MP-09"],
        "nota": "Distinguir el sentido exige un clasificador real (el "
        "triage con Gemini); no cabe en esta version simulada",
    },
]


def inherente(r):
    return puntaje(r["probabilidad"], r["impacto"])


def residual(r):
    d = r["residual"]
    return puntaje(d["probabilidad"], d["impacto"])


def huella():
    texto = json.dumps(RIESGOS, sort_keys=True, ensure_ascii=True)
    return hashlib.sha256(texto.encode()).hexdigest()[:12]


def cifra(valor):
    return f"{valor} {categoria(valor)}"


def escribir_registro():
    lineas = [
        "# Matriz de riesgos",
        "",
        f"Fecha: {date.today().isoformat()}",
        f"Huella de la matriz: {huella()}",
        f"Riesgos: {len(RIESGOS)}",
        "",
        "| ID | Riesgo | Inherente | Mitigacion | Evidencia "
        "| Estado | Residual | Supervision o nota |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in sorted(RIESGOS, key=lambda x: -residual(x)):
        extra = r.get("supervision") or r.get("nota", "")
        lineas.append(
            f"| {r['id']} | {r['riesgo']} | {cifra(inherente(r))} "
            f"| {r['mitigacion']} | {', '.join(r['evidencia'])} "
            f"| {r['estado']} | {cifra(residual(r))} | {extra} |"
        )
    REGISTRO.parent.mkdir(exist_ok=True)
    REGISTRO.write_text("\n".join(lineas) + "\n", encoding="utf-8")


def main(argumentos):
    for r in sorted(RIESGOS, key=lambda x: -residual(x)):
        linea = (
            f"{r['id']} {categoria(inherente(r)):8} -> "
            f"{categoria(residual(r)):8} {r['estado']:10} {r['riesgo']}"
        )
        print(textwrap.fill(linea, 70, subsequent_indent=" " * 8))
    if "--escribir" in argumentos:
        escribir_registro()
        print(f"\nRegistro escrito en {REGISTRO}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
