"""Lógica de negocio de Lex Innova. Aquí no hay nada de HTTP.

MODO SIMULADO: el triage y la búsqueda de orientaciones usan reglas simples
con un corpus ficticio, para que el servicio arranque y se pruebe sin clave
de Gemini. Cuando conectemos el flujo real (triage_lex.py y Chroma), solo
cambian las funciones `triage` y `buscar_orientaciones`; la API no cambia.
"""
import json
import os
import re
import threading
import unicodedata
from datetime import datetime, timezone

ADVERTENCIA = (
    "Esta es una orientación provisoria y general que debe ser confirmada "
    "por un abogado especialista."
)
ESTADO_INICIAL = "pendiente_revision_abogado"


class ModeloNoDisponible(Exception):
    """El modelo (Gemini) no respondió. La API la convierte en un 503."""


# --- Corpus ficticio de orientaciones generales (NO es asesoría legal) -----
# Nota: no hay orientación sobre penal ni sobre deslindes o muros. Es a
# propósito: sirve para comprobar que, sin respaldo, "fuentes" va vacía.
CORPUS = [
    {
        "fuente": "orientacion_despido_finiquito.md",
        "palabras": ("despid", "finiquito", "carta de aviso"),
        "texto": "En un despido conviene reunir el contrato, las liquidaciones "
        "y la carta de término. Existen plazos cortos para reclamar.",
    },
    {
        "fuente": "orientacion_horas_extra.md",
        "palabras": ("horas extra", "sobretiempo", "jornada"),
        "texto": "Las horas extra deben estar pactadas y registradas. "
        "Guarda tus registros de asistencia y liquidaciones.",
    },
    {
        "fuente": "orientacion_acoso_laboral.md",
        "palabras": ("acoso", "acosa", "hostig", "maltrato", "karin"),
        "texto": "Ante acoso o violencia en el trabajo existen procedimientos "
        "de denuncia. Conserva mensajes, fechas y testigos.",
    },
    {
        "fuente": "orientacion_pension_alimentos.md",
        "palabras": ("pension de alimentos", "pension alimenticia", "alimentos",
                     "cuidado personal"),
        "texto": "Para pensiones de alimentos se revisan los ingresos y las "
        "necesidades del menor. Reúne comprobantes de gastos.",
    },
    {
        "fuente": "orientacion_deudas_cobranza.md",
        "palabras": ("deuda", "cobranza", "pagare"),
        "texto": "Ante una cobranza, reúne el contrato, los pagos hechos y "
        "cualquier notificación recibida antes de responder.",
    },
    {
        "fuente": "orientacion_notificacion_sii.md",
        "palabras": ("sii", "impuesto", "iva"),
        "texto": "Ante una notificación tributaria, revisa los plazos que "
        "indica y reúne tus declaraciones y respaldos.",
    },
]

# Reglas de triage simulado: (materia, urgencia, palabras). Gana la primera.
REGLAS_TRIAGE = [
    ("ley_karin", "alta", ("acoso", "acosa", "hostig", "maltrato", "karin")),
    ("penal", "alta", ("denuncia", "querella", "robo", "estafa", "detenido")),
    ("laboral", "media", ("despid", "finiquito", "horas extra", "sobretiempo",
                          "sueldo",
                          "contrato de trabajo", "licencia")),
    ("familia", "media", ("alimentos", "pension alimenticia", "divorcio",
                          "cuidado personal",
                          "custodia")),
    ("tributario", "media", ("sii", "impuesto", "iva", "renta")),
    ("civil", "media", ("deuda", "cobranza", "arriendo", "pagare", "muro",
                        "deslinde", "herencia", "vecino")),
]


def normalizar(texto):
    """Minúsculas y sin tildes, para comparar palabras."""
    sin_tildes = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in sin_tildes if unicodedata.category(c) != "Mn")


def contiene(texto, palabras):
    """True si alguna palabra aparece al inicio de una palabra del texto.

    Así 'iva' no coincide con 'activa' ni 'sii' con 'asiismo'.
    """
    return any(re.search(r"\b" + re.escape(p), texto) for p in palabras)


def triage(relato):
    """Devuelve (materia, urgencia, resumen). Reemplazable por el real."""
    texto = normalizar(relato)
    materia, urgencia = "otra", "baja"
    for m, u, palabras in REGLAS_TRIAGE:
        if contiene(texto, palabras):
            materia, urgencia = m, u
            break
    resumen = relato.strip().replace("\n", " ")
    if len(resumen) > 140:
        resumen = resumen[:137] + "..."
    return materia, urgencia, resumen


def buscar_orientaciones(relato):
    """Devuelve la lista de entradas del corpus pertinentes al relato."""
    texto = normalizar(relato)
    return [e for e in CORPUS if contiene(texto, e["palabras"])]


def orientar(materia, encontradas):
    """Arma la orientación y la lista de fuentes. Solo cita lo recuperado."""
    if not encontradas:
        if materia == "otra":
            return "La consulta no parece un caso jurídico.", []
        return (
            "No tenemos una orientación general para este tema. Un abogado "
            "revisará tu caso.",
            [],
        )
    texto = " ".join(e["texto"] for e in encontradas)
    return texto, [e["fuente"] for e in encontradas]


# --- Registro de casos (archivo JSON por líneas) ---------------------------
_candado = threading.Lock()


def ruta_registro():
    return os.environ.get("REGISTRO_CASOS", "registro_casos.jsonl")


def _leer_registro():
    ruta = ruta_registro()
    if not os.path.exists(ruta):
        return []
    with open(ruta, encoding="utf-8") as archivo:
        return [json.loads(linea) for linea in archivo if linea.strip()]


def registrar_caso(materia, urgencia, n_caracteres):
    """Guarda el caso pendiente. No guarda el texto del relato (ver README)."""
    with _candado:
        caso_id = f"CASO-{len(_leer_registro()) + 1:04d}"
        fila = {
            "caso_id": caso_id,
            "estado": ESTADO_INICIAL,
            "materia": materia,
            "urgencia": urgencia,
            "n_caracteres": n_caracteres,
            "fecha": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        }
        with open(ruta_registro(), "a", encoding="utf-8") as archivo:
            archivo.write(json.dumps(fila, ensure_ascii=False) + "\n")
    return fila


def obtener_caso(caso_id):
    """Devuelve la fila del registro o None si no existe."""
    for fila in _leer_registro():
        if fila["caso_id"] == caso_id:
            return fila
    return None


SIN_RESPALDO = (
    "No tenemos una orientación general para este tema. Un abogado "
    "revisará tu caso."
)


def garantizar_respaldo(orientacion, fuentes):
    """Red de seguridad: si la orientacion no tiene respaldo en el corpus,
    se sustituye por el texto de "sin orientacion" y se vacian las fuentes.
    Al registro solo van los codigos de las reglas, nunca el texto."""
    import logging

    from servicio import fundamentacion

    textos = {e["fuente"]: e["texto"] for e in CORPUS}
    fijos = {SIN_RESPALDO, "La consulta no parece un caso jurídico."}
    problemas = fundamentacion.problemas_de_respaldo(
        orientacion, fuentes, textos, fijos
    )
    if problemas:
        codigos = ",".join(c for c, _ in problemas)
        logging.getLogger("servicio").warning(
            "orientacion sin respaldo codigos=%s", codigos
        )
        return SIN_RESPALDO, []
    return orientacion, fuentes


def procesar_caso(relato, tipo_cliente):
    """Flujo completo: triage, orientación, registro. Devuelve un dict."""
    materia, urgencia, resumen = triage(relato)
    orientacion, fuentes = orientar(materia, buscar_orientaciones(relato))
    orientacion, fuentes = garantizar_respaldo(orientacion, fuentes)
    fila = registrar_caso(materia, urgencia, len(relato))
    return {
        "caso_id": fila["caso_id"],
        "materia": materia,
        "urgencia": urgencia,
        "resumen": resumen,
        "orientacion_provisoria": orientacion,
        "fuentes": fuentes,
        "advertencia": ADVERTENCIA,
        "estado": ESTADO_INICIAL,
    }
