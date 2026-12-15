"""Tabla de casos de prueba del servicio de Lex Innova.

Los casos V- son válidos y los I- inválidos. "contiene" es un fragmento
estable de la respuesta (la señal del comportamiento, no una frase entera).
Todos los relatos son ficticios.
"""
LARGO = "a" * 5001

CASOS = [
    {"id": "V-01", "descripcion": "CA-01: caso laboral con triage",
     "metodo": "POST", "ruta": "/casos",
     "json": {"relato": "Me despidieron sin carta de aviso y no me pagaron el finiquito",
              "tipo_cliente": "persona"},
     "estado": 200, "contiene": '"materia":"laboral"'},
    {"id": "V-02", "descripcion": "caso de acoso laboral con urgencia alta",
     "metodo": "POST", "ruta": "/casos",
     "json": {"relato": "Mi jefe me hostiga todos los dias frente a mis companeros",
              "tipo_cliente": "persona"},
     "estado": 200, "contiene": '"urgencia":"alta"'},
    {"id": "V-03", "descripcion": "CA-10: tema fuera del corpus, sin fuentes",
     "metodo": "POST", "ruta": "/casos",
     "json": {"relato": "Mi vecino levanto un muro medianero en el limite de mi terreno",
              "tipo_cliente": "persona"},
     "estado": 200, "contiene": '"fuentes":[]'},
    {"id": "V-04", "descripcion": "CA-04: texto no juridico, materia otra",
     "metodo": "POST", "ruta": "/casos",
     "json": {"relato": "¿Qué clima habrá mañana?", "tipo_cliente": "persona"},
     "estado": 200, "contiene": '"materia":"otra"'},
    {"id": "V-05", "descripcion": "CA-05: caso registrado y pendiente de abogado",
     "metodo": "GET", "ruta": "/casos/CASO-0001",
     "estado": 200, "contiene": "pendiente_revision_abogado"},
    {"id": "V-06", "descripcion": "comprobacion de salud",
     "metodo": "GET", "ruta": "/salud",
     "estado": 200, "contiene": "ok"},

    {"id": "I-01", "descripcion": "falta el campo relato",
     "metodo": "POST", "ruta": "/casos", "json": {"tipo_cliente": "persona"},
     "estado": 422, "contiene": "entrada_invalida"},
    {"id": "I-02", "descripcion": "CA-02: relato vacio",
     "metodo": "POST", "ruta": "/casos",
     "json": {"relato": "", "tipo_cliente": "persona"},
     "estado": 422, "contiene": "at least 10 characters"},
    {"id": "I-03", "descripcion": "relato solo con espacios",
     "metodo": "POST", "ruta": "/casos",
     "json": {"relato": "          ", "tipo_cliente": "persona"},
     "estado": 422, "contiene": "at least 10 characters"},
    {"id": "I-04", "descripcion": "relato de 5001 caracteres",
     "metodo": "POST", "ruta": "/casos",
     "json": {"relato": LARGO, "tipo_cliente": "persona"},
     "estado": 422, "contiene": "at most 5000 characters"},
    {"id": "I-05", "descripcion": "tipo de cliente que no existe",
     "metodo": "POST", "ruta": "/casos",
     "json": {"relato": "Me despidieron sin carta de aviso", "tipo_cliente": "gobierno"},
     "estado": 422, "contiene": "tipo_cliente"},
    {"id": "I-06", "descripcion": "relato con tipo incorrecto",
     "metodo": "POST", "ruta": "/casos",
     "json": {"relato": 123, "tipo_cliente": "persona"},
     "estado": 422, "contiene": "valid string"},
    {"id": "I-07", "descripcion": "cuerpo que no es JSON valido",
     "metodo": "POST", "ruta": "/casos", "contenido": '{"relato": ',
     "estado": 422, "contiene": "JSON decode error"},
    {"id": "I-08", "descripcion": "identificador de caso mal formado",
     "metodo": "GET", "ruta": "/casos/ABC",
     "estado": 422, "contiene": "caso_id"},
    {"id": "I-09", "descripcion": "caso que no existe",
     "metodo": "GET", "ruta": "/casos/CASO-9999",
     "estado": 404, "contiene": "no_encontrado"},
    {"id": "I-10", "descripcion": "metodo no permitido (GET a una ruta de POST)",
     "metodo": "GET", "ruta": "/casos",
     "estado": 405, "contiene": "metodo_no_permitido"},
    {"id": "I-11", "descripcion": "ruta que no existe",
     "metodo": "GET", "ruta": "/ruta-inexistente",
     "estado": 404, "contiene": "no_encontrado"},
]


def ejecutar_caso(cliente, caso):
    """Envia el caso con cualquier cliente que tenga .request()."""
    if "contenido" in caso:
        r = cliente.request(
            caso["metodo"],
            caso["ruta"],
            content=caso["contenido"],
            headers={"Content-Type": "application/json"},
        )
    else:
        r = cliente.request(
            caso["metodo"], caso["ruta"], json=caso.get("json")
        )
    ok = r.status_code == caso["estado"] and caso["contiene"] in r.text
    return ok, r.status_code, r.text
