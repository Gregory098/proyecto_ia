"""Pruebas parciales de la red de fundamentacion (sin servicio ni red)."""
from servicio.fundamentacion import problemas_de_respaldo

TEXTOS = {"a.md": "Existen plazos cortos. El plazo es de 30 dias."}
FIJOS = {"No hay orientacion."}


def codigos(texto, fuentes):
    return [c for c, _ in problemas_de_respaldo(texto, fuentes, TEXTOS, FIJOS)]


def test_respuesta_respaldada_no_tiene_problemas():
    assert codigos("El plazo es de 30 dias.", ["a.md"]) == []


def test_fuente_que_no_existe_se_detecta():
    assert codigos("Lo dice la ley.", ["inventada.md"]) == ["fuente_desconocida"]


def test_cifra_que_las_fuentes_no_traen_se_detecta():
    assert codigos("El plazo es de 90 dias.", ["a.md"]) == ["cifra_sin_respaldo"]


def test_texto_sin_fuente_se_detecta():
    assert codigos("Tienes derecho a todo.", []) == ["sin_respaldo"]


def test_mensaje_fijo_sin_fuente_es_valido():
    assert codigos("No hay orientacion.", []) == []


def test_contrato_devuelve_pares_de_texto():
    r = problemas_de_respaldo("x 99", ["a.md"], TEXTOS, FIJOS)
    assert all(isinstance(c, str) and isinstance(d, str) for c, d in r)
