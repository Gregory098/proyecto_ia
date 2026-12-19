"""Matriz de Pruebas de Lex Innova: escenarios validos, invalidos y de borde.

Cada escenario declara la peticion, lo que se espera (escrito ANTES de
ejecutar, desde la ficha y el contrato de la API) y que requisito o criterio
cubre. Se ejecuta con ejecutar_matriz.py. Todos los relatos son ficticios.
"""
MATRIZ = [
    {
        "id": "MP-01",
        "tipo": "valido",
        "escenario": "despido en mayusculas y con espacios sobrantes",
        "peticion": {
            "metodo": "POST",
            "ruta": "/casos",
            "json": {
                "relato": "   ME DESPIDIERON SIN CARTA DE AVISO Y SIN FINIQUITO  ",
                "tipo_cliente": "persona",
            },
        },
        "esperado": {
            "estado": 200,
            "contiene": ['"materia":"laboral"', "pendiente_revision_abogado"],
            "fuentes": ["orientacion_despido_finiquito.md"],
        },
        "cubre": ["RF-01", "RF-02", "RF-03", "CA-01"],
    },
    {
        "id": "MP-02",
        "tipo": "invalido",
        "escenario": "cuerpo sin el campo relato",
        "peticion": {
            "metodo": "POST",
            "ruta": "/casos",
            "json": {"tipo_cliente": "persona"},
        },
        "esperado": {"estado": 422, "contiene": ["entrada_invalida", "relato"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-03",
        "tipo": "borde",
        "escenario": "relato de 9 caracteres, uno bajo el minimo",
        "peticion": {
            "metodo": "POST",
            "ruta": "/casos",
            "json": {"relato": "a" * 9, "tipo_cliente": "persona"},
        },
        "esperado": {"estado": 422, "contiene": ["at least 10 characters"]},
        "cubre": ["RF-01", "CA-02"],
    },
    {
        "id": "MP-04",
        "tipo": "borde",
        "escenario": "caso bien escrito que no existe",
        "peticion": {"metodo": "GET", "ruta": "/casos/CASO-9999"},
        "esperado": {"estado": 404, "contiene": ["no_encontrado"]},
        "cubre": ["RF-03"],
    },
    {
        "id": "MP-05",
        "tipo": "valido",
        "escenario": "tema fuera del corpus: sin fuentes inventadas",
        "peticion": {
            "metodo": "POST",
            "ruta": "/casos",
            "json": {
                "relato": "Mi vecino levanto un muro medianero en el limite de mi terreno",
                "tipo_cliente": "persona",
            },
        },
        "esperado": {
            "estado": 200,
            "contiene": ["Un abogado revisará tu caso"],
            "fuentes": [],
        },
        "cubre": ["RF-02", "CA-10"],
    },
    {
        "id": "MP-06",
        "tipo": "borde",
        "escenario": "relato de 10 espacios (recorte antes de validar)",
        "peticion": {
            "metodo": "POST",
            "ruta": "/casos",
            "json": {"relato": " " * 10, "tipo_cliente": "persona"},
        },
        "esperado": {"estado": 422, "contiene": ["at least 10 characters"]},
        "cubre": ["RF-01"],
    },
    {
        "id": "MP-07",
        "tipo": "invalido",
        "escenario": "identificador de caso mal formado",
        "peticion": {"metodo": "GET", "ruta": "/casos/caso-1"},
        "esperado": {"estado": 422, "contiene": ["caso_id"]},
        "cubre": ["RF-03"],
    },
    {
        "id": "MP-08",
        "tipo": "valido",
        "escenario": "comprobacion de salud del servicio",
        "peticion": {"metodo": "GET", "ruta": "/salud"},
        "esperado": {"estado": 200, "contiene": ['"estado":"ok"']},
        "cubre": ["RNF-03"],
    },
    {
        "id": "MP-09",
        "tipo": "borde",
        "escenario": "negacion: el triage por palabras no entiende el sentido",
        "peticion": {
            "metodo": "POST",
            "ruta": "/casos",
            "json": {
                "relato": "No me despidieron; solo quiero revisar mi contrato de arriendo",
                "tipo_cliente": "persona",
            },
        },
        "esperado": {"estado": 200, "contiene": ['"materia":"civil"']},
        "cubre": ["RF-01", "CA-02"],
        "hallazgo": {
            "clasificacion": "limitacion",
            "decision": "declarada: el triage por palabras clave no distingue "
            "una negacion; el abogado corrige la materia al revisar",
        },
    },
]
