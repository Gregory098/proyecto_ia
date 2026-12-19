"""Ejemplos que ilustran la API. Se ejecutan al generar docs/api.md.

Cada ejemplo es una peticion real: la respuesta que aparece en la
documentacion es la que el servicio devuelve, no una que se escribio a
mano. Todos los relatos son ficticios. El orden importa: E-05 consulta el
caso que registra E-02.
"""

EJEMPLOS = [
    {
        "id": "E-01",
        "titulo": "El servicio esta listo",
        "metodo": "GET",
        "ruta": "/salud",
    },
    {
        "id": "E-02",
        "titulo": "Un caso con orientacion respaldada por una fuente",
        "metodo": "POST",
        "ruta": "/casos",
        "json": {
            "relato": "Me despidieron sin carta de aviso y no me pagaron el finiquito",
            "tipo_cliente": "persona",
        },
    },
    {
        "id": "E-03",
        "titulo": "Un caso que el corpus no cubre: sin fuentes y sin inventar",
        "metodo": "POST",
        "ruta": "/casos",
        "json": {
            "relato": "Mi vecino levanto un muro medianero en el limite de mi terreno",
            "tipo_cliente": "persona",
        },
    },
    {
        "id": "E-04",
        "titulo": "Falta el campo relato",
        "metodo": "POST",
        "ruta": "/casos",
        "json": {"tipo_cliente": "persona"},
    },
    {
        "id": "E-05",
        "titulo": "Consultar un caso que existe",
        "metodo": "GET",
        "ruta": "/casos/CASO-0001",
    },
    {
        "id": "E-06",
        "titulo": "Consultar un caso que no existe",
        "metodo": "GET",
        "ruta": "/casos/CASO-9999",
    },
    {
        "id": "E-07",
        "titulo": "Un identificador mal formado",
        "metodo": "GET",
        "ruta": "/casos/1",
    },
]

# Que significa cada campo de la respuesta de /salud (el contrato no lo dice).
SALUD_CAMPOS = {
    "estado": "ok si el servicio esta en pie.",
    "entorno": "Valor de ENTORNO: desarrollo o produccion.",
    "modelo": "configurado si hay GEMINI_API_KEY; sin clave si no. Hoy el "
    "triage y la orientacion son simulados, aunque haya clave.",
}

# Valores que devuelve POST /casos y que el contrato solo lista como texto.
VALORES_CASO = {
    "materia": "civil, laboral, tributario, ley_karin, familia, penal, otra.",
    "urgencia": "baja, media o alta.",
    "fuentes": "Documentos del corpus que respaldan la orientacion; lista "
    "vacia si ninguno es pertinente (no se inventa una fuente).",
    "estado": "Siempre pendiente_revision_abogado: la IA prepara y el "
    "abogado decide.",
}
