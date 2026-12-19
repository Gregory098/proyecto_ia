"""Pruebas parciales de triage: materia, urgencia y resumen."""
from typing import get_args

from servicio.esquemas import Materia, Urgencia
from servicio.logica import triage


def test_despido_es_laboral_de_urgencia_media():
    materia, urgencia, _ = triage("Me despidieron sin carta de aviso")
    assert (materia, urgencia) == ("laboral", "media")


def test_acoso_es_ley_karin_de_urgencia_alta():
    materia, urgencia, _ = triage("Mi jefe me hostiga todos los dias")
    assert (materia, urgencia) == ("ley_karin", "alta")


def test_texto_no_juridico_es_otra_de_urgencia_baja():
    materia, urgencia, _ = triage("¿Que clima habra manana?")
    assert (materia, urgencia) == ("otra", "baja")


def test_resumen_largo_se_acorta_a_140_caracteres():
    resumen = triage("despido " + "a" * 300)[2]
    assert len(resumen) == 140
    assert resumen.endswith("...")


def test_resumen_corto_queda_igual_sin_espacios_de_los_extremos():
    assert triage("  Me despidieron ayer  ")[2] == "Me despidieron ayer"


def test_contrato_devuelve_tres_textos_con_materia_y_urgencia_validas():
    relatos = (
        "Me despidieron sin finiquito",
        "Mi jefe me hostiga",
        "Mi vecino levanto un muro",
        "Quiero denunciar un robo",
        "¿Que clima habra manana?",
        "",
    )
    for relato in relatos:
        resultado = triage(relato)
        assert len(resultado) == 3
        materia, urgencia, resumen = resultado
        assert materia in get_args(Materia)
        assert urgencia in get_args(Urgencia)
        assert isinstance(resumen, str)


def test_acosa_tambien_es_ley_karin():
    assert triage("Mi jefe me acosa todos los dias")[:2] == ("ley_karin", "alta")


def test_pension_alimenticia_es_familia():
    assert triage("Mi ex no paga la pensión alimenticia")[0] == "familia"


def test_sobretiempo_es_laboral():
    assert triage("Me obligan a trabajar sobretiempo")[0] == "laboral"
